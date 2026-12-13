import re
from datetime import date, datetime
from django import forms
from django.core.exceptions import ValidationError
from .models import BotOrder


class BookingForm(forms.ModelForm):
    class Meta:
        model = BotOrder
        fields = ['name', 'phone', 'email', 'event_date']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иван Иванов'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 (999) 000-00-00'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@mail.ru'}),
            'event_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    # Валидация телефона (если поле не пустое)
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            # Убираем пробелы, дефисы, скобки
            cleaned = re.sub(r'[\s\-\(\)]', '', phone)
            if not re.match(r'^\+7\d{10}$', cleaned):
                raise ValidationError('Введите номер в формате +7XXXXXXXXXX (10 цифр после +7)')
        return phone

    # Валидация даты: не должна быть в прошлом
    def clean_event_date(self):
        event_date = self.cleaned_data.get('event_date')
        if event_date:
            # Если поле ещё строка — преобразуем в дату
            if isinstance(event_date, str):
                try:
                    event_date = datetime.strptime(event_date, '%Y-%m-%d').date()
                except ValueError:
                    raise ValidationError('Некорректный формат даты')
            # Теперь сравниваем даты
            if event_date < date.today():
                raise ValidationError('Дата мероприятия не может быть в прошлом. Выберите сегодняшнюю или будущую дату.')
        return event_date

    # Общая валидация (межполевая) – пример: если дата слишком далеко
    def clean(self):
        cleaned_data = super().clean()
        event_date = cleaned_data.get('event_date')
        if event_date:
            if isinstance(event_date, str):
                try:
                    event_date = datetime.strptime(event_date, '%Y-%m-%d').date()
                except ValueError:
                    pass  # если не удалось преобразовать — не проверяем
            if event_date and event_date > date(2030, 12, 31):
                raise ValidationError('Дата не может быть позднее 31.12.2030.')
        return cleaned_data
