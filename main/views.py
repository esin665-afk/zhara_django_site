import os
import requests
from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, TemplateView
from django.urls import reverse_lazy
from django.utils import timezone  # <-- ПРАВИЛЬНЫЙ ИМПОРТ
from .models import BotOrder, Song, Event
from .forms import BookingForm
from django.core.mail import send_mail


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
        email = form.cleaned_data.get('email')  # <-- Берем email из формы

        # 1. Отправляем в Telegram
        text = f"🔥 Новая заявка!\n👤 {name}\n📞 {phone}\n📅 {event_date}\n📧 {email}"

        # Проверяем, нужно ли использовать прокси (только на сервере)
        proxies = None
        if os.environ.get('USE_PROXY') == 'True':
            proxies = {
                "http": "socks5h://127.0.0.1:40000",
                "https": "socks5h://127.0.0.1:40000"
            }

        try:
            requests.post(
                f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"},
                proxies=proxies,  # <-- ТЕПЕРЬ ИСПОЛЬЗУЕТСЯ ПЕРЕМЕННАЯ
                timeout=10,
            )
        except Exception as e:
            print(f"Ошибка Telegram: {e}")

        # 2. ОТПРАВЛЯЕМ ПИСЬМО КЛИЕНТУ (НОВЫЙ КОД)
        if email:
            try:
                send_mail(
                    subject='Спасибо за заявку!',
                    message=f'Здравствуйте, {name}!\n\nМы получили вашу заявку на {event_date}. Менеджер свяжется с вами в ближайшее время.',
                    from_email=None,
                    recipient_list=[email],
                    fail_silently=False,
                )
                print("Письмо успешно отправлено!")
            except Exception as e:
                # Если почта недоступна, мы просто пишем ошибку, но не роняем сайт
                print(f"Ошибка отправки email: {e}")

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
