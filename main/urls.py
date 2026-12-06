from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    path('', views.index, name='index'),
    path('contacts/', views.contacts, name='contacts'),
    path('booking/', views.booking, name='booking'),

    # ВОТ ЭТИ ДВЕ СТРОЧКИ НУЖНО ДОБАВИТЬ:
    path('afisha/', views.EventListView.as_view(), name='afisha'),
    path('afisha/<int:pk>/', views.EventDetailView.as_view(), name='event_detail'),
]
