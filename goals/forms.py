from django import forms
from .models import Goal

class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['title', 'description', 'category', 'status', 'progress', 'total_days', 'start_date']
        widgets = {
            'start_date': forms.DateInput(attrs={
                'type': 'date',
            }),
            'progress': forms.NumberInput(attrs={'min': 0, 'max': 100}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'start_date': 'Start Date (set a past date if already in progress)',
        }
        help_texts = {
            'start_date': 'Example: if you started 5 days ago, pick that date — progress will calculate automatically.',
            'total_days': 'Total number of days for this goal.',
        }