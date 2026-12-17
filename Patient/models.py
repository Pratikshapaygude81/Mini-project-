from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class CustomUser(AbstractUser):
    username=None
    email=models.EmailField(unique=True)
    phone_number=models.CharField(
        max_length=10,
        unique=True,
        null=True,
        blank=True
    )

    USERNAME_FIELD="email"
    REQUIRED_FIELDS=[]

    def __str__(self):
        return self.email
