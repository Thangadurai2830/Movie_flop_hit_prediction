from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    """
    Custom user model for future extensibility.
    Inherits all fields from AbstractUser:
    - username, email, first_name, last_name, password, etc.
    Add extra fields below as needed (e.g., profile_image, bio, etc.)
    """
    # Example for extension:
    # profile_image = models.ImageField(upload_to="profile_images/", null=True, blank=True)
    pass