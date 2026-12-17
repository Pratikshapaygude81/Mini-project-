# Mini Project – Authentication System

## Overview

This project focuses on implementing an authentication system using Django REST Framework.

The authentication workflow consists of four main API endpoints: Register, Login, Verify OTP, and Logout.

## Authentication Endpoints

| No. | Endpoint | Method | Description |
|---|---|---|---|
| 1 | `/api/register/` | POST | Register a new user. |
| 2 | `/api/login/` | POST | Authenticate a user using login credentials. |
| 3 | `/api/verify-otp/` | POST | Verify the OTP sent during the login process. |
| 4 | `/api/logout/` | POST | Log out the authenticated user and invalidate the relevant authentication token or session. |

## Authentication Flow

1. **Register:** A new user creates an account by providing the required details.
2. **Login:** The registered user submits their credentials.
3. **Verify OTP:** The user verifies the OTP received during login to complete the authentication process.
4. **Logout:** The authenticated user logs out of the application.

## Technology Stack

- Python
- Django
- Django REST Framework
- Git and GitHub

## Project Structure

The project will be organized into separate modules to maintain clean code and separation of responsibilities.

## Development Workflow

The project follows a three-branch Git workflow:

- `main` – Stable code.
- `stage` – Staging and verification.
- `dev` – Active development.

## Project Status

Authentication implementation is in progress.
