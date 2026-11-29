import os
import requests
from django.core.management.base import BaseCommand
from dotenv import load_dotenv

load_dotenv()


class Command(BaseCommand):
    help = "Проверяет связь с Telegram API и отправляет тестовое сообщение"

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE("📡 Проверяем связь с Telegram..."))

        token = os.getenv("TELEGRAM_BOT_TOKEN")
        chat_id = os.getenv("TELEGRAM_CHAT_ID")

        if not token or not chat_id:
            self.stdout.write(
                self.style.ERROR(
                    "❌ Ошибка: в .env не найдены TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID"
                )
            )
            return

        url = f"https://api.telegram.org/bot{token}/sendMessage"
        text = "🟢 Тест связи с сервером ЖАРА: всё работает отлично!"

        try:
            # Используем наш прокси, который мы настраивали на сервере
            proxies = {
                "http": "socks5h://127.0.0.1:40000",
                "https": "socks5h://127.0.0.1:40000",
            }

            response = requests.post(
                url,
                json={"chat_id": chat_id, "text": text},
                proxies=proxies,
                timeout=10,
            )

            if response.status_code == 200:
                self.stdout.write(
                    self.style.SUCCESS(
                        "✅ Успех! Тестовое сообщение отправлено в Telegram."
                    )
                )
            else:
                self.stdout.write(
                    self.style.ERROR(
                        f"❌ Ошибка Telegram: {response.status_code} {response.text}"
                    )
                )
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Ошибка соединения: {e}"))
            self.stdout.write(
                self.style.WARNING("💡 Возможно, WARP (прокси) отключился на сервере.")
            )
