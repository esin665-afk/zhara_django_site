from django.urls import path
from . import views
from django.views.generic import TemplateView


app_name = 'main'

urlpatterns = [
    path('', views.index, name='index'),
    path('contacts/', views.contacts, name='contacts'),
    path('booking/', views.BookingCreateView.as_view(), name='booking'), # Новый CBV
    path('repertoire/', views.SongListView.as_view(), name='repertoire'), # <-- НОВЫЙ КОД (CBV)
    # Добавляем страницу успеха (она просто показывает HTML)
    path('success/', TemplateView.as_view(template_name='main/success.html'), name='success'),
    # Маршруты для CBV (обрати внимание на .as_view())
    path('afisha/', views.EventListView.as_view(), name='afisha'),
    path('afisha/<int:pk>/', views.EventDetailView.as_view(), name='event_detail'),
]