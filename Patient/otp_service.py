
import secrets
import hmac
import hashlib
import json

from django.conf import settings
from django.core.mail import send_mail
from redis.exceptions import WatchError

from config.redis_client import redis_client


def generate_otp():
    """
    Generate a cryptographically secure 6-digit OTP.
    """
    return f"{secrets.randbelow(1000000):06d}"


def hash_otp(user_id, otp):
    """
    Generate HMAC hash of OTP.
    """
    secret_key = settings.OTP_HMAC_KEY

    if not secret_key:
        raise ValueError("OTP HMAC key is not configured")

    message = f"{user_id}:{otp}".encode()

    return hmac.new(
        secret_key.encode(),
        message,
        hashlib.sha256
    ).hexdigest()


def store_otp_challenge(user_id, otp):
    """
    Store hashed OTP and challenge information in Redis.
    """

    challenge_id = secrets.token_urlsafe(32)

    otp_hash = hash_otp(user_id, otp)

    challenge_data = {
        "user_id": user_id,
        "otp_hash": otp_hash,
        "attempts": 0
    }

    redis_key = f"otp:challenge:{challenge_id}"

    redis_client.set(
        redis_key,
        json.dumps(challenge_data),
        ex=300
    )

    return challenge_id


def create_and_send_otp(user):
    """
    Generate OTP, store its hash in Redis,
    and send OTP to the user's email.
    """

    otp = generate_otp()

    challenge_id = store_otp_challenge(user.id, otp)

    try:
        send_mail(
            subject="Login OTP Verification",
            message=f"Your login OTP is {otp}. It is valid for 5 minutes.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False
        )

    except Exception:
        redis_client.delete(f"otp:challenge:{challenge_id}")
        raise

    return challenge_id


def verify_otp(challenge_id, submitted_otp):
    """
    Verify OTP with maximum 5 incorrect attempts.
    """

    redis_key = f"otp:challenge:{challenge_id}"

    for _ in range(3):

        with redis_client.pipeline() as pipe:

            try:
                pipe.watch(redis_key)

                challenge = pipe.get(redis_key)

                if not challenge:
                    return "expired"

                challenge_data = json.loads(challenge)

                attempts = challenge_data["attempts"]
                user_id = challenge_data["user_id"]

                if attempts >= 5:
                    pipe.multi()
                    pipe.delete(redis_key)
                    pipe.execute()
                    return "locked"

                stored_hash = challenge_data["otp_hash"]

                submitted_hash = hash_otp(
                    user_id,
                    submitted_otp
                )

                # Correct OTP
                if hmac.compare_digest(
                    stored_hash,
                    submitted_hash
                ):
                    pipe.multi()
                    pipe.delete(redis_key)
                    pipe.execute()

                    return ("verified",user_id)

                # Incorrect OTP
                attempts += 1

                ttl = pipe.ttl(redis_key)

                if ttl <= 0:
                    pipe.multi()
                    pipe.delete(redis_key)
                    pipe.execute()
                    return "expired"

                pipe.multi()

                if attempts >= 5:
                    pipe.delete(redis_key)
                    pipe.execute()
                    return "locked"

                challenge_data["attempts"] = attempts

                pipe.set(
                    redis_key,
                    json.dumps(challenge_data),
                    ex=ttl
                )

                pipe.execute()

                return "invalid"

            except WatchError:
                continue

    return "retry"
