import os
import logging

import requests
from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import ListView, DetailView, CreateView

from .models import BotOrder, Song, Event, ContactMessage
from .forms import BookingForm, ContactForm
from django.views.generic.edit import CreateView



logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")


def index(request):
    """Главная страница сайта."""
    return render(request, "main/index.html")


class ContactsView(CreateView):
    model = ContactMessage
    form_class = ContactForm
    template_name = 'main/contacts.html'
    success_url = reverse_lazy('main:contacts')


# --- БРОНИРОВАНИЕ (CBV) ---
class BookingCreateView(CreateView):
    """Форма бронирования на основе CreateView."""
    model = BotOrder
    form_class = BookingForm
    template_name = 'main/booking.html'
    success_url = reverse_lazy('main:success')

    def form_valid(self, form):
        response = super().form_valid(form)

        name = form.cleaned_data['name']
        phone = form.cleaned_data['phone']
        event_date = form.cleaned_data['event_date']
        email = form.cleaned_data.get('email')

        # 1. Отправляем в Telegram
        text = f"🔥 Новая заявка!\n👤 {name}\n📞 {phone}\n📅 {event_date}\n📧 {email}"

        proxies = None
        if os.environ.get('USE_PROXY') == 'True':
            proxies = {
                "http": "socks5h://127.0.0.1:40000",
                "https": "socks5h://127.0.0.1:40000",
            }

        try:
            resp = requests.post(
                f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"},
                proxies=proxies,
                timeout=10,
            )
            if not resp.ok:
                logger.error(
                    "Telegram ответил %s: %s", resp.status_code, resp.text
                )
            else:
                logger.info("Заявка отправлена в Telegram")
        except Exception:
            logger.exception("Ошибка Telegram")

        # 2. Отправляем письмо клиенту
        if email:
            logger.info("Пробую отправить письмо на %s", email)
            try:
                send_mail(
                    subject='Спасибо за заявку!',
                    message=(
                        f'Здравствуйте, {name}!\n\n'
                        f'Мы получили вашу заявку на {event_date}. '
                        f'Менеджер свяжется с вами в ближайшее время.'
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    fail_silently=False,
                )
                logger.info("Письмо успешно отправлено на %s", email)
            except Exception:
                logger.exception("Ошибка отправки email на %s", email)
        else:
            logger.warning("Email не указан в форме — письмо не отправляем")

        return response


# --- РЕПЕРТУАР (CBV) ---
class SongListView(ListView):
    """Страница с репертуаром группы."""
    model = Song
    template_name = 'repertoire/repertoire.html'
    context_object_name = 'songs'


# --- АФИША (CBV) ---
class EventListView(ListView):
    model = Event
    template_name = 'main/afisha.html'
    context_object_name = 'events'
    paginate_by = 4

    def get_queryset(self):
        return Event.objects.filter(
            is_published=True,
            date__gte=timezone.now(),
        ).order_by('date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_events'] = self.get_queryset().count()
        return context


class EventDetailView(DetailView):
    """Детальная страница конкретного концерта."""
    model = Event
    template_name = 'main/event_detail.html'
    context_object_name = 'event'
