from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

class CustomUserAdmin(UserAdmin):
    model = User
    fieldsets = UserAdmin.fieldsets + (
        ('Additional', {'fields': ('role', 'phone_number', 'location', 'bio', 'document')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional', {'fields': ('role', 'phone_number')}),
    )

admin.site.register(User, CustomUserAdmin)
