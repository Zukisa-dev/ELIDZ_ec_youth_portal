from django.contrib import admin
from .models import Opportunity, Application

@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'stakeholder', 'status', 'closing_date', 'created_at')
    list_filter = ('category', 'status')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('user', 'opportunity', 'status', 'applied_at')
    list_filter = ('status',)
