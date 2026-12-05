from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    r"^\+?\d{10,15}$", "Enter a valid phone number: 10-15 digits, optional leading +."
)
