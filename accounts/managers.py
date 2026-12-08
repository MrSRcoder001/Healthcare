"""Custom user manager using email as the unique authentication identifier."""

from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    """Manager for the custom User model with email-based login."""

    def create_user(self, email: str, name: str, password: str | None = None, **extra_fields):
        """Create and save a regular User with the given email, name, and password."""
        if not email:
            raise ValueError("An email address must be provided.")
        if not name or not name.strip():
            raise ValueError("A full name must be provided.")
        if not password:
            raise ValueError("A password must be provided.")

        normalized_email = self.normalize_email(email).lower()
        user = self.model(email=normalized_email, name=name.strip(), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, name: str, password: str | None = None, **extra_fields):
        """Create and save a SuperUser with administrative privileges."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email=email, name=name, password=password, **extra_fields)
