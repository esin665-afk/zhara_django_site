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
    'placeholder': '+7 (999) 000-00-00',
    'type': 'tel',
    'inputmode': 'tel',
    'maxlength': '18',
    'autocomplete': 'tel',
}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@mail.ru'}),
            'event_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    # Валидация телефона (если поле не пустое)
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')

        if not phone:
            return phone

        cleaned = re.sub(r'[\s\-\(\)]', '', phone)

        # Начинается с 8 — должно быть ровно 11 цифр
        if cleaned.startswith('8'):
            if len(cleaned) == 11 and cleaned.isdigit():
                return '+7' + cleaned[1:]
            raise ValidationError(
                'Введите номер в формате +7XXXXXXXXXX (10 цифр) или 8XXXXXXXXXX'
            )

        # Уже с +7 — 10 цифр после +7
        if cleaned.startswith('+7'):
            if len(cleaned) == 12 and cleaned[2:].isdigit():
                return cleaned
            raise ValidationError(
                'Введите номер в формате +7XXXXXXXXXX (10 цифр) или 8XXXXXXXXXX'
            )

        # Начинается с 7 без плюса — 11 цифр
        if cleaned.startswith('7'):
            if len(cleaned) == 11 and cleaned.isdigit():
                return '+' + cleaned
            raise ValidationError(
                'Введите номер в формате +7XXXXXXXXXX (10 цифр) или 8XXXXXXXXXX'
            )

        # 10 цифр без кода страны — допускаем только мобильные (начинаются с 9)
        if len(cleaned) == 10 and cleaned.isdigit():
            if cleaned.startswith('9'):
                return '+7' + cleaned
            raise ValidationError(
                'Введите номер в формате +7XXXXXXXXXX (10 цифр) или 8XXXXXXXXXX'
            )

        raise ValidationError(
            'Введите номер в формате +7XXXXXXXXXX (10 цифр) или 8XXXXXXXXXX'
        )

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
