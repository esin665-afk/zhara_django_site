import os
import requests
from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, TemplateView
from django.urls import reverse_lazy
from django.utils import timezone  # <-- ПРАВИЛЬНЫЙ ИМПОРТ
from .models import BotOrder, Song, Event
from .forms import BookingForm

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")


def index(request):
    """Главная страница сайта."""
    return render(request, "main/index.html")


def contacts(request):
    """Страница с контактами."""
    return render(request, "main/contacts.html")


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

        text = (
            f"🔥 Новая заявка с сайта!\n\n"
            f"👤 Имя: {name}\n"
            f"📞 Телефон: {phone}\n"
            f"📅 Дата: {event_date}"
        )

        try:
            requests.post(
                f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"},
                proxies={"http": "socks5h://127.0.0.1:40000", "https": "socks5h://127.0.0.1:40000"},
                timeout=10,
            )
        except Exception as e:
            print(f"Ошибка Telegram: {e}")

        return response


# --- РЕПЕРТУАР (CBV) ---
class SongListView(ListView):
    """Страница с репертуаром группы."""
    model = Song
    template_name = 'repertoire/repertoire.html'
    context_object_name = 'songs'


# --- АФИША (CBV) ---
# Оставили только ОДИН класс с правильной фильтрацией
class EventListView(ListView):
    model = Event
    template_name = 'main/afisha.html'
    context_object_name = 'events'
    paginate_by = 4

    def get_queryset(self):
        return Event.objects.filter(
            is_published=True,
            date__gte=timezone.now()
        ).order_by('date')

    # --- ВОТ ЭТОТ НОВЫЙ МЕТОД ---
    def get_context_data(self, **kwargs):
        # Получаем стандартный контекст (со списком events)
        context = super().get_context_data(**kwargs)
        # Добавляем в контекст количество найденных концертов
        context['total_events'] = self.get_queryset().count()
        return context


class EventDetailView(DetailView):
    """Детальная страница конкретного концерта."""
    model = Event
    template_name = 'main/event_detail.html'
    context_object_name = 'event'
