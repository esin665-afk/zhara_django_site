from django import forms
from .models import BotOrder

class BookingForm(forms.ModelForm):
    class Meta:
        model = BotOrder
        fields = ['name', 'phone', 'event_date']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иван Иванов'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 (999) 000-00-00'}),
            'event_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
