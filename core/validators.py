import os

from django.core.exceptions import ValidationError


ALLOWED_DOC_EXTENSIONS = {'.pdf', '.doc', '.docx', '.png', '.jpg', '.jpeg'}
MAX_UPLOAD_SIZE_MB = 5


def validate_secure_document(file_obj):
    """Validate extension and size for uploaded documents."""
    ext = os.path.splitext(file_obj.name)[1].lower()
    if ext not in ALLOWED_DOC_EXTENSIONS:
        raise ValidationError(
            "Unsupported file type. Please upload PDF, Word or image documents."
        )
    validate_document_size(file_obj)


def validate_document_size(file_obj):
    """Limit uploads to 5MB to reduce storage abuse."""
    max_size = MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file_obj.size > max_size:
        raise ValidationError(f"File too large. Maximum size is {MAX_UPLOAD_SIZE_MB}MB.")
