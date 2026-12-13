from django.urls import path
from django.views.generic import TemplateView  # <-- ДОБАВИЛИ ИМПОРТ
from . import views

app_name = 'main'

urlpatterns = [
    path('', views.index, name='index'),
    path('contacts/', views.ContactsView.as_view(), name='contacts'),
    path('repertoire/', views.SongListView.as_view(), name='repertoire'),

    # ВОТ ЗДЕСЬ ИЗМЕНЕНИЯ:
    # Вместо views.booking пишем views.BookingCreateView.as_view()
    path('booking/', views.BookingCreateView.as_view(), name='booking'),

    # Добавляем маршрут для страницы "Спасибо"
    path('success/', TemplateView.as_view(template_name='main/success.html'), name='success'),

    # Маршруты для CBV (Афиша)
    path('afisha/', views.EventListView.as_view(), name='afisha'),
    path('afisha/<int:pk>/', views.EventDetailView.as_view(), name='event_detail'),
]
