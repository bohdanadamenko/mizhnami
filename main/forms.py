from django import forms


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
