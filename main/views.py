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
def repertoire(request):
    """Страница с репертуаром группы."""
    songs = Song.objects.all()  # Достаем все песни из базы
    return render(request, "main/repertoire.html", {"songs": songs})


class EventListView(ListView):
    """Страница со списком всех концертов (Афиша)."""
    model = Event
    template_name = 'main/afisha.html' # Шаблон, который мы создадим
    context_object_name = 'events' # Под каким именем список попадет в шаблон
    queryset = Event.objects.filter(is_published=True) # Показываем только опубликованные


class EventDetailView(DetailView):
    """Детальная страница конкретного концерта."""
    model = Event
    template_name = 'main/event_detail.html'
    context_object_name = 'event'
