from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from core.validators import validate_secure_document


class Opportunity(models.Model):
    CATEGORY_TYPES = (
        ('job', 'Job'),
        ('bursary', 'Bursary'),
        ('internship', 'Internship'),
        ('learnership', 'Learnership'),
    )
    STATUS_CHOICES = (
        ('pending', 'Pending review'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
    )

    category = models.CharField(max_length=20, choices=CATEGORY_TYPES)
    title = models.CharField(max_length=255)
    summary = models.CharField(
        max_length=280,
        help_text="Short elevator pitch that appears on the listings.",
        blank=True,
    )
    description = models.TextField()
    location = models.CharField(max_length=255, blank=True)
    slots = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    closing_date = models.DateField()
    stakeholder = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'stakeholder'}
    )
    attachment = models.FileField(
        upload_to='opportunity_docs/',
        blank=True,
        null=True,
        validators=[validate_secure_document],
    )
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=30, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['closing_date', '-created_at']

    def __str__(self):
        return self.title

    @property
    def is_open(self):
        return self.status == 'approved' and self.closing_date >= timezone.localdate()


class Application(models.Model):
    STATUS_OPTIONS = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_OPTIONS, default='pending')
    notes = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'opportunity')
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.user.username} -> {self.opportunity.title}"


class SiteMetric(models.Model):
    label = models.CharField(max_length=50, primary_key=True, default='global')
    total_visits = models.PositiveBigIntegerField(default=0)
    unique_visitors = models.PositiveBigIntegerField(default=0)
    last_reset = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Metrics ({self.label})"
