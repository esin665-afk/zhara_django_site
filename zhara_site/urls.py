from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView  # <-- Обязательно добавь
from django.contrib.sitemaps.views import sitemap
from main.sitemaps import StaticViewSitemap

sitemaps = {
    'static': StaticViewSitemap,
}

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls', namespace='main')),
    path('repertoire/', include('repertoire.urls')),

    # ВОТ СТРОЧКА ДЛЯ ЯНДЕКСА:
    path('yandex_3595ed46261dfb08.html',
         TemplateView.as_view(template_name='yandex_3595ed46261dfb08.html', content_type='text/html')),
# ВОТ СТРОЧКА ДЛЯ GOOGLE (подставь свое имя файла):
    path('google1234567890abcdef.html', TemplateView.as_view(template_name='google1234567890abcdef.html', content_type='text/html')),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),
]
