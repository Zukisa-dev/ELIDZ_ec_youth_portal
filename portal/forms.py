from django import forms

from .models import Opportunity


class OpportunityForm(forms.ModelForm):
    closing_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
    )

    class Meta:
        model = Opportunity
        fields = [
            'category',
            'title',
            'summary',
            'description',
            'location',
            'slots',
            'closing_date',
            'attachment',
            'contact_email',
            'contact_phone',
        ]
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'summary': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'slots': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'attachment': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'contact_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'contact_phone': forms.TextInput(attrs={'class': 'form-control'}),
        }

