import os
import requests
from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, TemplateView # <-- ДОБАВИЛИ CreateView и TemplateView
from django.urls import reverse_lazy # <-- ДОБАВИЛИ reverse_lazy
from .models import BotOrder, Song, Event
from .forms import BookingForm # <-- ИМПОРТ ФОРМЫ

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")


def index(request):
    """Главная страница сайта."""
    return render(request, "main/index.html")


def contacts(request):
    """Страница с контактами."""
    return render(request, "main/contacts.html")


# --- СТАРУЮ ФУНКЦИЮ МЫ ЗАКОММЕНТИРОВАЛИ, ЧТОБЫ ОНА НЕ МЕШАЛА ---
# def booking(request):
#     if request.method != "POST":
#         return render(request, "main/booking.html")
#     name = request.POST.get("name", "").strip()
#     ... и так далее ...


# --- НОВЫЙ КЛАСС ДЛЯ БРОНИРОВАНИЯ (CBV) ---
class BookingCreateView(CreateView):
    """Форма бронирования на основе CreateView."""
    model = BotOrder
    form_class = BookingForm
    template_name = 'main/booking.html'
    success_url = reverse_lazy('main:success')

    def form_valid(self, form):
        # 1. Django сам сохраняет заявку в базу данных
        response = super().form_valid(form)

        # 2. Достаем очищенные данные из формы
        name = form.cleaned_data['name']
        phone = form.cleaned_data['phone']
        event_date = form.cleaned_data['event_date']

        # 3. Отправляем в Telegram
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

        # 4. Возвращаем ответ (Django перенаправит на success_url)
        return response


# --- ОСТАЛЬНЫЕ КЛАССЫ ОСТАВЛЯЕМ БЕЗ ИЗМЕНЕНИЙ ---
class SongListView(ListView):
    """Страница с репертуаром группы."""
    model = Song
    template_name = 'repertoire/repertoire.html'
    context_object_name = 'songs'


class EventListView(ListView):
    model = Event
    template_name = 'main/afisha.html'
    context_object_name = 'events'
    queryset = Event.objects.filter(is_published=True)
    paginate_by = 4


class EventDetailView(DetailView):
    """Детальная страница конкретного концерта."""
    model = Event
    template_name = 'main/event_detail.html'
    context_object_name = 'event'
