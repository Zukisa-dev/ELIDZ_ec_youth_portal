from django.contrib.auth.models import AbstractUser
from django.db import models

from core.validators import validate_secure_document


class User(AbstractUser):
    USER_ROLES = (
        ('youth', 'Youth User'),
        ('stakeholder', 'Stakeholder'),
    )
    role = models.CharField(max_length=20, choices=USER_ROLES, default='youth')
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    location = models.CharField(max_length=200, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    document = models.FileField(
        upload_to='user_docs/',
        blank=True,
        null=True,
        validators=[validate_secure_document],
    )

    def __str__(self):
        return self.username
