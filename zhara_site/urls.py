from django.contrib import admin
from django.urls import path, include
from django.contrib.sitemaps.views import sitemap
from django.views.generic import TemplateView
from main.sitemaps import StaticViewSitemap

# Создаем словарь с картами сайта
sitemaps = {
    'static': StaticViewSitemap,
}

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls', namespace='main')),
    path('repertoire/', include('repertoire.urls')),

    # ВОТ ЭТА СТРОЧКА ДЛЯ ЯНДЕКСА:
    path('yandex_3595ed46261dfb08.html',
         TemplateView.as_view(template_name='yandex_3595ed46261dfb08.html', content_type='text/html')),

    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),
]
