import logging
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from .content import get_faqs, get_states, get_topics
from .forms import BookingForm, is_spam_content, make_form_token, verify_form_token
from .notifications import notify_booking

logger = logging.getLogger(__name__)

DEFAULT_GREETING = 'Добрий день! Хочу дізнатися про індивідуальну консультацію.'


def _with_greeting(url, text=DEFAULT_GREETING):
    """Додає м’яке привітання ?text=... до посилань WhatsApp і особистого Telegram (не ботів)."""
    if not url:
        return url
    parsed = urlparse(url)
    # Telegram-боти не використовують ?text=, для них залишаємо посилання як є
    if parsed.netloc.endswith('t.me') and parsed.path.lower().rstrip('/').endswith('bot'):
        return url
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    if 'text' in query or 'start' in query:
        return url
    query['text'] = text
    return urlunparse(parsed._replace(query=urlencode(query)))


def index(request):
    telegram_raw = getattr(settings, 'TELEGRAM_DIRECT_URL', 'https://t.me/prostir_mizhnami_bot')
    whatsapp_raw = getattr(settings, 'WHATSAPP_DIRECT_URL', 'https://wa.me/380000000000')
    return render(request, 'main/index.html', {
        'topics': get_topics(),
        'states': get_states(),
        'faqs': get_faqs(),
        'telegram_url': _with_greeting(telegram_raw),
        'whatsapp_url': _with_greeting(whatsapp_raw),
        'enable_analytics': not settings.DEBUG,
        'form_token': make_form_token(),
    })


@require_POST
def booking_create(request):
    # Антиспам-перевірки: JS-підтвердження та підписаний тайм-токен (захист від миттєвих ботів)
    if request.POST.get('js_ok') != '1' or not verify_form_token(request.POST.get('form_token', '')):
        logger.info('Заблоковано бот-заявку (js_ok/form_token)')
        return JsonResponse({'ok': True})

    form = BookingForm(request.POST)
    if not form.is_valid():
        if 'website' in form.errors:
            # спрацювала приманка: імітуємо успіх, нічого не надсилаючи
            logger.info('Заблоковано бот-заявку (honeypot)')
            return JsonResponse({'ok': True})
        return JsonResponse({'ok': False, 'errors': form.errors}, status=400)

    if is_spam_content(form.cleaned_data['name'], form.cleaned_data['topic']):
        logger.info('Заблоковано спам-заявку за контентом: %s', form.cleaned_data['name'])
        return JsonResponse({'ok': True})

    notified = notify_booking(
        form.cleaned_data['name'],
        form.cleaned_data['contact'],
        form.cleaned_data['topic'],
    )
    if not notified:
        return JsonResponse({'ok': False, 'errors': {'__all__': ['delivery']}}, status=502)
    return JsonResponse({'ok': True})


@require_GET
def privacy_policy(request):
    return render(request, 'main/privacy.html')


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
        '  <url>\n'
        '    <loc>https://mizhnami.space/privacy/</loc>\n'
        '    <changefreq>yearly</changefreq>\n'
        '    <priority>0.3</priority>\n'
        '  </url>\n'
        '</urlset>\n'
    )
    return HttpResponse(body, content_type='application/xml; charset=utf-8')
