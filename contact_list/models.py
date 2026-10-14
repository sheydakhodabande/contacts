from django.db import models
from django.urls import reverse
from django.utils.text import slugify

class ContactsManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(
            category=Contact.Category.FAMILY)
    
class Contact(models.Model):

    class Category(models.TextChoices):
        FAMILY = 'FA', 'خانواده'
        FRIEND = 'FR', 'دوستان'
        WORK = 'WO', 'همکاران'
        OTHER = 'OT', 'سایر'

    first_name = models.CharField(max_length=50, verbose_name='نام')
    last_name = models.CharField(max_length=50, verbose_name='نام خانوادگی', blank=True, null=True)
    phone_number = models.CharField(max_length=15, verbose_name='شماره تلفن')
    slug = models.SlugField(max_length=100,
                            blank=True,
                            unique=True,
                            allow_unicode=True,
                            verbose_name='اسلاگ')
    category = models.CharField(
        max_length=2,
        choices=Category.choices,
        default=Category.OTHER,
        verbose_name='دسته‌بندی'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ به‌روزرسانی')
    objects = models.Manager()
    family_contacts = ContactsManager()

    def __str__(self):
        return self.first_name + ' ' + self.last_name if self.last_name else self.first_name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            name = self.first_name
            if self.last_name:
                name += '-' + self.last_name
            self.slug = slugify(name, allow_unicode=True)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse("contact_detail", args=[self.slug])
    
    class Meta:
        ordering = ['first_name']
        indexes = [
            models.Index(fields=['first_name', 'last_name'])
        ]
        verbose_name = 'مخاطب'
        verbose_name_plural = 'مخاطبین'