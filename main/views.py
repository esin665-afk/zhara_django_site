import os
import requests
from django.shortcuts import render
from django.views.generic import ListView, DetailView
from .models import BotOrder, Song, Event # <-- добавили Event


TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")


def index(request):
    """Главная страница сайта."""
    return render(request, "main/index.html")


def contacts(request):
    """Страница с контактами."""
    return render(request, "main/contacts.html")


def booking(request):
    if request.method != "POST":
        return render(request, "main/booking.html")

    name = request.POST.get("name", "").strip()
    phone = request.POST.get("phone", "").strip()
    event_date = request.POST.get("event_date", "").strip()

    if not name or not phone:
        return render(request, "main/booking.html", {"error": "Укажите имя и телефон"})

    BotOrder.objects.create(
        name=name,
        phone=phone,
        event_date=event_date,
        status="Новый",
    )

    text = (
        f"🔥 Новая заявка с сайта!\n\n"
        f"👤 Имя: {name}\n"
        f"📞 Телефон: {phone}\n"
        f"📅 Дата: {event_date}"
    )

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"},
            proxies={
                "http": "socks5h://127.0.0.1:40000",
                "https": "socks5h://127.0.0.1:40000",
            },
            timeout=10,
        )
        if not response.ok:
            print(f"Telegram ответил ошибкой: {response.status_code} {response.text}")
        else:
            print("Уведомление отправлено")
    except Exception as e:
        print(f"Ошибка Telegram: {e}")

    return render(request, "main/success.html")


# --- НОВАЯ ФУНКЦИЯ ДЛЯ РЕПЕРТУАРА ---
class SongListView(ListView):
    """Страница с репертуаром группы."""
    model = Song
    # Укажи тот путь, где реально лежит файл.
    # Если он в templates/repertoire/ — пиши 'repertoire/repertoire.html'
    # Если в templates/main/ — пиши 'main/repertoire.html'
    template_name = 'repertoire/repertoire.html'
    context_object_name = 'songs'

class EventListView(ListView):
    model = Event
    template_name = 'main/afisha.html'
    context_object_name = 'events'
    queryset = Event.objects.filter(is_published=True)
    paginate_by = 4 # <-- ВОТ ЭТА МАГИЯ

class EventDetailView(DetailView):
    """Детальная страница конкретного концерта."""
    model = Event
    template_name = 'main/event_detail.html'
    context_object_name = 'event'
