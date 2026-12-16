import time
from unittest import mock

from django.test import SimpleTestCase, override_settings
from django.urls import reverse

from . import content
from .forms import make_form_token


@override_settings(SECURE_SSL_REDIRECT=False)
class BookingTests(SimpleTestCase):
    def setUp(self):
        self.url = reverse('main:booking')

    def _valid_meta(self, age_seconds=5):
        return {
            'js_ok': '1',
            'form_token': make_form_token(now=int(time.time()) - age_seconds),
        }

    def test_index_ok(self):
        self.assertEqual(self.client.get(reverse('main:index')).status_code, 200)

    @mock.patch('main.views.notify_booking', return_value=True)
    def test_valid_booking_sent(self, notify):
        r = self.client.post(self.url, {**self._valid_meta(), 'name': 'Анна', 'contact': '@anna', 'topic': 'тривога'})
        self.assertEqual(r.status_code, 200)
        notify.assert_called_once_with('Анна', '@anna', 'тривога')

    @mock.patch('main.views.notify_booking', return_value=True)
    def test_valid_booking_with_tme_link_in_contact_allowed(self, notify):
        r = self.client.post(
            self.url,
            {**self._valid_meta(), 'name': 'Анна', 'contact': 'https://t.me/anna', 'topic': 'хочу на консультацію'},
        )
        self.assertEqual(r.status_code, 200)
        notify.assert_called_once_with('Анна', 'https://t.me/anna', 'хочу на консультацію')

    @mock.patch('main.views.notify_booking', return_value=False)
    def test_delivery_failure_reported(self, notify):
        r = self.client.post(self.url, {**self._valid_meta(), 'name': 'Анна', 'contact': '@anna'})
        self.assertEqual(r.status_code, 502)

    @mock.patch('main.views.notify_booking')
    def test_missing_fields_rejected(self, notify):
        r = self.client.post(self.url, {**self._valid_meta(), 'name': '', 'contact': ''})
        self.assertEqual(r.status_code, 400)
        errors = r.json()['errors']
        self.assertIn('звертатися', errors['name'][0])
        self.assertIn('telegram', errors['contact'][0])
        notify.assert_not_called()

    @mock.patch('main.views.notify_booking')
    def test_honeypot_not_sent(self, notify):
        r = self.client.post(self.url, {**self._valid_meta(), 'name': 'Бот', 'contact': 'x', 'website': 'http://spam'})
        self.assertEqual(r.status_code, 200)
        notify.assert_not_called()

    @mock.patch('main.views.notify_booking')
    def test_seo_spam_silently_blocked(self, notify):
        r = self.client.post(
            self.url,
            {
                **self._valid_meta(),
                'name': 'Theodore Wilding',
                'contact': '9057445049',
                'topic': "Hey\nFeature mizhnami.space in Google's Search Index! Include mizhnami.space today: indexdomain.pro",
            },
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'ok': True})
        notify.assert_not_called()

    @mock.patch('main.views.notify_booking')
    def test_instant_bot_submission_blocked(self, notify):
        r = self.client.post(self.url, {**self._valid_meta(age_seconds=0), 'name': 'Бот', 'contact': '12345'})
        self.assertEqual(r.status_code, 200)
        notify.assert_not_called()

    @mock.patch('main.views.notify_booking')
    def test_missing_js_flag_blocked(self, notify):
        r = self.client.post(
            self.url,
            {'form_token': make_form_token(now=int(time.time()) - 10), 'name': 'Бот', 'contact': '12345'},
        )
        self.assertEqual(r.status_code, 200)
        notify.assert_not_called()

    def test_get_not_allowed(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

    @override_settings(DEBUG=False, TELEGRAM_BOT_TOKEN='', TELEGRAM_CHAT_ID='')
    def test_no_telegram_in_production_fails(self):
        r = self.client.post(self.url, {**self._valid_meta(), 'name': 'Анна', 'contact': '@anna'})
        self.assertEqual(r.status_code, 502)


class TelegramNotificationTests(SimpleTestCase):
    @override_settings(TELEGRAM_BOT_TOKEN='fake-token', TELEGRAM_CHAT_ID='-100123')
    @mock.patch('urllib.request.urlopen')
    def test_notify_booking_success(self, mock_urlopen):
        from .notifications import notify_booking
        mock_resp = mock.MagicMock()
        mock_resp.status = 200
        mock_urlopen.return_value.__enter__.return_value = mock_resp

        result = notify_booking('Олена', '@olena', 'тривога')
        self.assertTrue(result)
        mock_urlopen.assert_called_once()
        req = mock_urlopen.call_args[0][0]
        self.assertIn('botfake-token/sendMessage', req.full_url)
        self.assertIn(b'chat_id=-100123', req.data)
        self.assertIn('%D0%9E%D0%BB%D0%B5%D0%BD%D0%B0'.encode(), req.data)  # Олена urlencoded

    @override_settings(TELEGRAM_BOT_TOKEN='fake-token', TELEGRAM_CHAT_ID='-100123')
    @mock.patch('urllib.request.urlopen')
    def test_notify_booking_http_error_handled(self, mock_urlopen):
        import io
        import urllib.error
        from .notifications import notify_booking

        err = urllib.error.HTTPError(
            'https://api.telegram.org', 400, 'Bad Request',
            {}, io.BytesIO(b'{"ok":false,"description":"Bad Request: chat not found"}')
        )
        mock_urlopen.side_effect = err

        result = notify_booking('Олена', '@olena', 'тест')
        self.assertFalse(result)

    @override_settings(TELEGRAM_BOT_TOKEN='fake-token', TELEGRAM_CHAT_ID='-100123')
    @mock.patch('urllib.request.urlopen')
    def test_notify_booking_timeout_handled(self, mock_urlopen):
        import urllib.error
        from .notifications import notify_booking

        mock_urlopen.side_effect = urllib.error.URLError('timed out')
        result = notify_booking('Олена', '@olena')
        self.assertFalse(result)

    @override_settings(DEBUG=True, TELEGRAM_BOT_TOKEN='', TELEGRAM_CHAT_ID='')
    def test_notify_booking_debug_fallback(self):
        from .notifications import notify_booking
        # У режимі DEBUG без налаштованого токена заявка успішно логується
        self.assertTrue(notify_booking('Тест', '@contact'))

    @override_settings(DEBUG=False, TELEGRAM_BOT_TOKEN='', TELEGRAM_CHAT_ID='')
    def test_notify_booking_prod_missing_token_fails(self):
        from .notifications import notify_booking
        self.assertFalse(notify_booking('Тест', '@contact'))


@override_settings(SECURE_SSL_REDIRECT=False)
class ContentTests(SimpleTestCase):
    def test_states_and_topics_present(self):
        self.assertEqual(len(content.get_states()), 3)
        self.assertEqual(len(content.get_topics()), 4)

    def test_topics_have_icon_and_booking_topic(self):
        for t in content.get_topics():
            self.assertTrue(t['icon_path'])
            self.assertTrue(t['booking_topic'])

    def test_index_renders_content(self):
        html = self.client.get(reverse('main:index')).content.decode()
        for t in content.get_topics():
            self.assertIn(t['title'], html)
        for faq in content.get_faqs():
            self.assertIn(faq['question'], html)
        self.assertIn('og-cover.jpg', html)
        self.assertIn('rel="canonical"', html)
        self.assertIn('application/ld+json', html)
        self.assertIn('FAQPage', html)

    def test_messenger_greeting_helper(self):
        from .views import _with_greeting
        wa = _with_greeting('https://wa.me/380991112233')
        self.assertIn('?text=', wa)
        tg_user = _with_greeting('https://t.me/sophia_space')
        self.assertIn('?text=', tg_user)
        tg_bot = _with_greeting('https://t.me/prostir_mizhnami_bot')
        self.assertEqual(tg_bot, 'https://t.me/prostir_mizhnami_bot')

    def test_robots_and_sitemap(self):
        r_robots = self.client.get(reverse('main:robots_txt'))
        self.assertEqual(r_robots.status_code, 200)
        self.assertIn('Sitemap: https://mizhnami.space/sitemap.xml', r_robots.content.decode())

        r_sitemap = self.client.get(reverse('main:sitemap_xml'))
        self.assertEqual(r_sitemap.status_code, 200)
        self.assertIn('<loc>https://mizhnami.space/</loc>', r_sitemap.content.decode())
        self.assertIn('<loc>https://mizhnami.space/privacy/</loc>', r_sitemap.content.decode())

    def test_privacy_page_ok(self):
        r = self.client.get(reverse('main:privacy'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('політика конфіденційності', r.content.decode())
