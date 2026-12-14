"""
Authentication service — handles user registration and credential validation.

Design Pattern: Service Layer — encapsulates business logic so that
views remain thin and testable. All DB writes happen inside atomic
transactions for consistency.
"""

import secrets
from datetime import timedelta
from django.db import transaction
from django.contrib.auth import authenticate
from django.utils import timezone
from django.utils.text import slugify

from auth_service.logger import get_logger
from auth_service.models import Organization, User, UserVerification

logger = get_logger(__name__)
def _mask_email(email: str) -> str:
    if not email or "@" not in email: return email
    user, domain = email.split("@", 1)
    if len(user) <= 2: return f"***@{domain}"
    return f"{user[0]}***{user[-1]}@{domain}"


class AuthenticationError(Exception):
    """Raised when authentication fails."""
    pass


class RegistrationError(Exception):
    """Raised when registration fails."""
    pass


class AuthService:
    """
    Handles user registration and authentication.

    Registration creates both an Organization and an admin User
    atomically. Authentication validates credentials and updates
    last_login.
    """

    @transaction.atomic()
    def register_user(
        self,
        organization_name: str,
        email: str,
        password: str,
        first_name: str = "",
        last_name: str = "",
    ) -> tuple[User, Organization]:
        """
        Register a new organization and its first admin user.

        Args:
            organization_name: Display name for the organization.
            email: Admin user's email (must be unique).
            password: Admin user's password.
            first_name: Optional first name.
            last_name: Optional last name.

        Returns:
            Tuple of (user, organization).

        Raises:
            RegistrationError: If email is already taken or org slug conflicts.
        """
        # Check for existing email
        if User.objects.filter(email=email).exists():
            logger.warning(
                "Registration failed: duplicate email",
                extra={"email": _mask_email(email)},
            )
            raise RegistrationError("A user with this email already exists.")

        # Generate unique slug
        base_slug = slugify(organization_name)
        slug = base_slug
        counter = 1
        while Organization.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        # Create organization
        organization = Organization.objects.create(
            name=organization_name,
            slug=slug,
        )

        # Create admin user (held in inactive state until verified)
        user = User.objects.create_user(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            organization=organization,
            role=User.Role.ADMIN,
            is_active=False,
        )

        # Generate 6-digit OTP
        otp = "".join([str(secrets.randbelow(10)) for _ in range(6)])
        UserVerification.objects.create(
            user=user,
            token=otp,  # We store the OTP in the token field
            verification_type=UserVerification.Type.EMAIL_VERIFICATION,
            expires_at=timezone.now() + timedelta(minutes=15),  # OTPs expire faster (15 mins)
        )

        # Trigger verification email
        from auth_service.tasks import send_verification_email
        send_verification_email.delay(email=email, token=otp)

        logger.info(
            "User registered (pending verification)",
            extra={
                "org_id": organization.id,
                "user_id": user.id,
                "email": _mask_email(email),
            },
        )

        return user, organization

    def authenticate_user(self, email: str, password: str) -> User:
        """
        Validate credentials and return the user.

        Args:
            email: User's email address.
            password: User's password.

        Returns:
            Authenticated User instance.

        Raises:
            AuthenticationError: If credentials are invalid or user is inactive.
        """
        # First check if the user exists and is inactive (unverified)
        # Django's authenticate() returns None for inactive users,
        # so we need to check this separately to give a proper error message.
        try:
            existing_user = User.objects.get(email=email)
            if not existing_user.is_active and existing_user.check_password(password):
                logger.warning(
                    "Authentication failed: inactive user",
                    extra={"email": _mask_email(email), "user_id": existing_user.id},
                )
                raise AuthenticationError("Please verify your email to activate your account.")
        except User.DoesNotExist:
            pass

        user = authenticate(email=email, password=password)

        if user is None:
            logger.warning(
                "Authentication failed: invalid credentials",
                extra={"email": _mask_email(email)},
            )
            raise AuthenticationError("Invalid email or password.")

        # Update last_login
        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])

        logger.info(
            "User authenticated successfully",
            extra={
                "user_id": user.id,
                "org_id": user.organization_id,
                "email": _mask_email(email),
            },
        )

        return user

    def verify_email(self, email: str, otp: str) -> User:
        """Verify a user's email using the provided 6-digit OTP."""
        try:
            user = User.objects.get(email=email)
            verification = UserVerification.objects.filter(
                user=user,
                token=otp,
                verification_type=UserVerification.Type.EMAIL_VERIFICATION,
                is_used=False,
                expires_at__gt=timezone.now(),
            ).latest("created_at")
        except (User.DoesNotExist, UserVerification.DoesNotExist):
            raise AuthenticationError("Invalid or expired verification code.")

        user.is_active = True
        user.save(update_fields=["is_active"])

        verification.is_used = True
        verification.save(update_fields=["is_used"])

        logger.info("Email verified successfully (OTP)", extra={"user_id": user.id})
        return user

    def resend_verification_otp(self, email: str):
        """Regenerates and resends a verification OTP."""
        try:
            user = User.objects.get(email=email, is_active=False)
        except User.DoesNotExist:
            # If user doesn't exist or is already active, we fail silently or return error
            # For verification, we want to be more explicit if the account is already active
            user_exists = User.objects.filter(email=email).first()
            if user_exists and user_exists.is_active:
                 raise AuthenticationError("This account is already verified.")
            return

        # Generate new 6-digit OTP
        otp = "".join([str(secrets.randbelow(10)) for _ in range(6)])
        
        # Invalidate old OTPs for this user
        UserVerification.objects.filter(
            user=user, 
            verification_type=UserVerification.Type.EMAIL_VERIFICATION,
            is_used=False
        ).update(is_used=True)

        UserVerification.objects.create(
            user=user,
            token=otp,
            verification_type=UserVerification.Type.EMAIL_VERIFICATION,
            expires_at=timezone.now() + timedelta(minutes=15),
        )

        # Trigger verification email
        from auth_service.tasks import send_verification_email
        send_verification_email.delay(email=email, token=otp)

        logger.info("Verification OTP resent", extra={"user_id": user.id, "email": _mask_email(email)})

    def request_password_reset(self, email: str):
        """Sends a password reset OTP if the user exists."""
        try:
            user = User.objects.get(email=email, is_active=True)
        except User.DoesNotExist:
            return  # Fail silently to avoid user enumeration

        # Generate 6-digit OTP
        otp = "".join([str(secrets.randbelow(10)) for _ in range(6)])
        UserVerification.objects.create(
            user=user,
            token=otp,
            verification_type=UserVerification.Type.PASSWORD_RESET,
            expires_at=timezone.now() + timedelta(minutes=15),
        )

        # Trigger reset email
        from auth_service.tasks import send_password_reset_email
        send_password_reset_email.delay(email=email, token=otp)

        logger.info("Password reset requested", extra={"user_id": user.id, "email": _mask_email(email)})

    def reset_password(self, email: str, otp: str, new_password: str):
        """Resets a user's password using the provided 6-digit OTP."""
        try:
            user = User.objects.get(email=email)
            verification = UserVerification.objects.filter(
                user=user,
                token=otp,
                verification_type=UserVerification.Type.PASSWORD_RESET,
                is_used=False,
                expires_at__gt=timezone.now(),
            ).latest("created_at")
        except (User.DoesNotExist, UserVerification.DoesNotExist):
            raise AuthenticationError("Invalid or expired reset code.")

        user.set_password(new_password)
        user.save(update_fields=["password"])

        verification.is_used = True
        verification.save(update_fields=["is_used"])

        logger.info("Password reset successful (OTP)", extra={"user_id": user.id})

    def update_profile(self, user: User, **fields) -> User:
        """
        Update allowed profile fields on a user.

        Args:
            user: The user instance to update.
            **fields: Key-value pairs of fields to update.

        Returns:
            Updated User instance.
        """
        allowed_fields = {"first_name", "last_name"}
        update_data = {k: v for k, v in fields.items() if k in allowed_fields}

        if not update_data:
            raise AuthenticationError("No valid fields provided.")

        for field, value in update_data.items():
            setattr(user, field, value)
        user.save(update_fields=list(update_data.keys()))

        logger.info(
            "User profile updated",
            extra={"user_id": user.id, "updated_fields": list(update_data.keys())},
        )
        return user
