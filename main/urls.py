from django.urls import path
from django.views.generic.base import RedirectView

from . import views

app_name = 'main'

urlpatterns = [
    path('', views.index, name='index'),
    path('booking/', views.booking_create, name='booking'),
    path('privacy/', views.privacy_policy, name='privacy'),
    path('robots.txt', views.robots_txt, name='robots_txt'),
    path('sitemap.xml', views.sitemap_xml, name='sitemap_xml'),
    path('favicon.ico', RedirectView.as_view(url='/static/main/img/favicon.ico', permanent=True)),
]
