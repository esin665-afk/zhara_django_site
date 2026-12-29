import re
from datetime import date, datetime
from django import forms
from django.core.exceptions import ValidationError
from .models import BotOrder, ContactMessage


class BookingForm(forms.ModelForm):
    class Meta:
        model = BotOrder
        fields = ['name', 'phone', 'email', 'event_date']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иван Иванов'}),
            'phone': forms.TextInput(attrs={
    'class': 'form-control',
    'placeholder': '8 (999) 000-00-00'
}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@mail.ru'}),
            'event_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    # Валидация телефона (если поле не пустое)
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')

        # Если поле пустое — возвращаем как есть, форму не роняем
        if not phone:
            return phone

        # Убираем пробелы, дефисы, скобки
        cleaned = re.sub(r'[\s\-\(\)]', '', phone)

        # Если номер начинается с 8 — заменяем на +7
        if cleaned.startswith('8') and len(cleaned) == 11 and cleaned[1:].isdigit():
            cleaned = '+7' + cleaned[1:]
        # Если это просто 10 цифр — добавляем +7
        elif len(cleaned) == 10 and cleaned.isdigit():
            cleaned = '+7' + cleaned
        # Если уже +7 и 11 цифр — оставляем
        elif cleaned.startswith('+7') and len(cleaned) == 12 and cleaned[1:].isdigit():
            pass
        else:
            raise ValidationError(
                'Введите номер в формате +7XXXXXXXXXX (10 цифр) или 8XXXXXXXXXX'
            )

        return cleaned

    # Валидация даты: не должна быть в прошлом
    def clean_event_date(self):
        event_date = self.cleaned_data.get('event_date')

        if not event_date:
            return event_date

        # Если пришла строка — парсим в дату
        if isinstance(event_date, str):
            try:
                parsed_date = datetime.strptime(event_date, '%Y-%m-%d').date()
            except ValueError:
                raise ValidationError('Некорректный формат даты')
        else:
            parsed_date = event_date

        # Нельзя выбрать дату в прошлом
        if parsed_date < date.today():
            raise ValidationError(
                'Дата мероприятия не может быть в прошлом. Выберите сегодняшнюю или будущую дату.'
            )

        # Возвращаем строку, т.к. в модели event_date — CharField
        return parsed_date.strftime('%Y-%m-%d')

    def clean(self):
        cleaned_data = super().clean()
        event_date = cleaned_data.get('event_date')

        if event_date:
            if isinstance(event_date, str):
                try:
                    parsed_date = datetime.strptime(event_date, '%Y-%m-%d').date()
                except ValueError:
                    return cleaned_data
            else:
                parsed_date = event_date

            if parsed_date > date(2030, 12, 31):
                raise ValidationError('Дата не может быть позднее 31.12.2030.')

        return cleaned_data


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ваше имя'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@mail.ru'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Ваше сообщение...'}),
        }
