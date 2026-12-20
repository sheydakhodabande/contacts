from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.forms import inlineformset_factory

from .models import Contact, Image, Account


User = get_user_model()


# Contact Form
class ContactForm(forms.ModelForm):

    class Meta:
        model = Contact
        fields = [
            'first_name',
            'last_name',
            'phone_number',
            'category',
        ]

    labels = {
        'first_name': 'نام',
        'last_name': 'نام خانوادگی',
        'phone_number': 'شماره تلفن',
        'category': 'دسته‌بندی',
    }

    widgets = {
        'first_name': forms.TextInput(
            attrs={'placeholder': 'نام'}
        ),
        'last_name': forms.TextInput(
            attrs={'placeholder': 'نام خانوادگی'}
        ),
        'phone_number': forms.TextInput(
            attrs={
                'placeholder': '09123456789',
                'inputmode': 'numeric'
            }
        ),
        'category': forms.Select(),
    }

    def clean_phone_number(self):
        phone = self.cleaned_data['phone_number']

        if not phone.isascii() or not phone.isdigit():
            raise forms.ValidationError(
                'شماره تلفن باید فقط شامل اعداد انگلیسی باشد.'
            )

        if len(phone) != 11:
            raise forms.ValidationError(
                'شماره تلفن باید ۱۱ رقم باشد.'
            )

        if not phone.startswith('09'):
            raise forms.ValidationError(
                'شماره تلفن باید با 09 شروع شود.'
            )

        return phone


    # Image Form
class ImageForm(forms.ModelForm):

    class Meta:
        model = Image
        fields = [
            'title',
            'image_file',
            'description',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].required = False

    labels = {
        'title': 'عنوان تصویر',
        'image_file': 'فایل تصویر',
        'description': 'توضیحات',
    }

    widgets = {
        'title': forms.TextInput(
            attrs={'placeholder': 'عنوان تصویر'}
        ),
        'image_file': forms.ClearableFileInput(),
        'description': forms.Textarea(
            attrs={
                'rows': 3,
                'placeholder': 'توضیحات تصویر'
            }
        ),
    }


# Contact Image Formset
ImageFormSet = inlineformset_factory(
    Contact,
    Image,
    form=ImageForm,
    extra=1,
    can_delete=True,
)


    # Search Form
class SearchForm(forms.Form):

    query = forms.CharField(
        label='جستجو',
        max_length=100,
        required=False,
        widget=forms.TextInput(
            attrs={'placeholder': 'نام یا شماره تلفن مخاطب'}
        )
    )


    # User Registration Form
class UserRegForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        label='ایمیل'
    )

    first_name = forms.CharField(
        max_length=150,
        required=False,
        label='نام'
    )

    last_name = forms.CharField(
        max_length=150,
        required=False,
        label='نام خانوادگی'
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
        ]

    labels = {
        'username': 'نام کاربری',
        'first_name': 'نام',
        'last_name': 'نام خانوادگی',
        'email': 'ایمیل',
    }

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'این ایمیل قبلاً ثبت شده است.'
            )

        return email


    # User Edit Form
class UserEditForm(forms.ModelForm):

    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'email',
        ]

    labels = {
        'first_name': 'نام',
        'last_name': 'نام خانوادگی',
        'email': 'ایمیل',
    }

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.instance.pk).exists():

            raise forms.ValidationError(
                'این ایمیل قبلاً توسط کاربر دیگری ثبت شده است.'
            )

        return email


    # Account Edit Form
class AccountEditForm(forms.ModelForm):

    class Meta:
        model = Account
        fields = [
            'bio',
            'date_of_birth',
            'job',
            'photo',
        ]

    labels = {
        'bio': 'درباره من',
        'date_of_birth': 'تاریخ تولد',
        'job': 'شغل',
        'photo': 'تصویر پروفایل',
    }

    widgets = {
        'bio': forms.Textarea(
            attrs={'rows': 4}
        ),
        'date_of_birth': forms.DateInput(
            attrs={'type': 'date'},
            format='%Y-%m-%d'
        ),
        'job': forms.TextInput(
            attrs={'placeholder': 'شغل شما'}
        ),
    }
