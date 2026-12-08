from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from .content import get_states, get_topics
from .forms import BookingForm
from .notifications import notify_booking


def index(request):
    return render(request, 'main/index.html', {
        'topics': get_topics(),
        'states': get_states(),
        'telegram_url': getattr(settings, 'TELEGRAM_DIRECT_URL', 'https://t.me/prostir_mizhnami_bot'),
        'whatsapp_url': getattr(settings, 'WHATSAPP_DIRECT_URL', 'https://wa.me/380000000000'),
        'enable_analytics': not settings.DEBUG,
    })


@require_POST
def booking_create(request):
    form = BookingForm(request.POST)
    if not form.is_valid():
        if 'website' in form.errors:
            # спрацювала приманка: імітуємо успіх, нічого не надсилаючи
            return JsonResponse({'ok': True})
        return JsonResponse({'ok': False, 'errors': form.errors}, status=400)
    notified = notify_booking(
        form.cleaned_data['name'],
        form.cleaned_data['contact'],
        form.cleaned_data['topic'],
    )
    if not notified:
        return JsonResponse({'ok': False, 'errors': {'__all__': ['delivery']}}, status=502)
    return JsonResponse({'ok': True})


@require_GET
def robots_txt(request):
    body = (
        'User-agent: *\n'
        'Allow: /\n'
        'Disallow: /booking/\n\n'
        'Sitemap: https://mizhnami.space/sitemap.xml\n'
    )
    return HttpResponse(body, content_type='text/plain; charset=utf-8')


@require_GET
def sitemap_xml(request):
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        '  <url>\n'
        '    <loc>https://mizhnami.space/</loc>\n'
        '    <changefreq>weekly</changefreq>\n'
        '    <priority>1.0</priority>\n'
        '  </url>\n'
        '</urlset>\n'
    )
    return HttpResponse(body, content_type='application/xml; charset=utf-8')
