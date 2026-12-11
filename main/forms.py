import re
import time

from django import forms
from django.core import signing

_SIGNER = signing.Signer(salt='mizhnami-booking-v1')

# Посилання або домени у темі/імені — типова ознака SEO/рекламного спаму
_URL_OR_DOMAIN_RE = re.compile(
    r'(?:https?://|www\.|'
    r'\b[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?'
    r'\.(?:com|net|org|pro|io|space|xyz|site|online|info|biz|co|top|click|link|shop|store|agency|digital|tech|ai|ru|ua)\b)',
    re.IGNORECASE,
)

# Типові фрази автоматичних SEO- та маркетинг-ботів
_SPAM_PHRASES_RE = re.compile(
    r'(?:search\s+index|google\s+search|feature\s+\S+\s+in\s+google|'
    r'index\s+your|submit\s+your\s+site|backlink|link\s+building|'
    r'guest\s+post|rank\s+higher|seo\s+service|web\s+traffic|'
    r'marketing\s+proposal|crypto\s+invest|casino|viagra)',
    re.IGNORECASE,
)


def make_form_token(now=None):
    ts = int(time.time() if now is None else now)
    return _SIGNER.sign(str(ts))


def verify_form_token(token, min_age=2, max_age=43200, now=None):
    if not token:
        return False
    try:
        raw = _SIGNER.unsign(token)
        issued_at = int(raw)
    except (signing.BadSignature, ValueError, TypeError):
        return False
    current = int(time.time() if now is None else now)
    age = current - issued_at
    return min_age <= age <= max_age


def is_spam_content(name, topic):
    text = f'{name or ""} {topic or ""}'
    if _URL_OR_DOMAIN_RE.search(text):
        return True
    if _SPAM_PHRASES_RE.search(text):
        return True
    return False


class BookingForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        strip=True,
        error_messages={
            'required': 'підкажіть, будь ласка, як до вас можна звертатися',
            'max_length': 'ім’я занадто довге — достатньо до 100 символів',
        },
    )
    contact = forms.CharField(
        max_length=150,
        strip=True,
        error_messages={
            'required': 'залиште ваш нік у telegram або номер телефону для зв’язку',
            'max_length': 'контакт занадто довгий — перевірте, будь ласка, правильність запису',
        },
    )
    topic = forms.CharField(
        max_length=1000,
        required=False,
        strip=True,
        error_messages={
            'max_length': 'опис вийшов дуже об’ємним — скоротіть його до 1000 символів, а деталі ми обговоримо на зустрічі',
        },
    )
    # приманка для ботів: людина це поле не бачить і не заповнює
    website = forms.CharField(required=False)

    def clean_website(self):
        if self.cleaned_data['website']:
            raise forms.ValidationError('spam')
        return ''
