
import os
import uuid

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import models
from django.db.models.signals import pre_delete, post_save
from django.dispatch import receiver
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from django_resized import ResizedImageField


User = get_user_model()


# Contact Manager
class ContactsManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(
            category=Contact.Category.FAMILY
        )


    # Contact Model
class Contact(models.Model):

    class Category(models.TextChoices):
        FAMILY = 'FA', 'خانواده'
        FRIEND = 'FR', 'دوستان'
        WORK = 'WO', 'همکاران'
        OTHER = 'OT', 'سایر'

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='contacts',
        verbose_name='مالک'
    )

    first_name = models.CharField(
        max_length=50,
        verbose_name='نام'
    )

    last_name = models.CharField(
        max_length=50,
        verbose_name='نام خانوادگی',
        blank=True,
        null=True
    )

    phone_number = models.CharField(
        max_length=15,
        verbose_name='شماره تلفن'
    )

    slug = models.SlugField(
        max_length=100,
        blank=True,
        allow_unicode=True,
        verbose_name='اسلاگ'
    )

    category = models.CharField(
        max_length=2,
        choices=Category.choices,
        default=Category.OTHER,
        verbose_name='دسته‌بندی'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ایجاد'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='تاریخ به‌روزرسانی'
    )

    objects = models.Manager()
    family_contacts = ContactsManager()

    def __str__(self):
        if self.last_name:
            return f'{self.first_name} {self.last_name}'
        return self.first_name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            name = self.first_name

            if self.last_name:
                name += '-' + self.last_name

            base_slug = slugify(name, allow_unicode=True)

            if not base_slug:
                base_slug = 'contact'

            slug = base_slug
            counter = 2

            while Contact.objects.filter(
                owner=self.owner,
                slug=slug
            ).exclude(pk=self.pk).exists():

                suffix = f'-{counter}'
                slug = f'{base_slug[:100 - len(suffix)]}{suffix}'
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)


    def get_absolute_url(self):
        return reverse('contact_detail', args=[self.slug])

    class Meta:
        ordering = ['first_name']
        constraints = [
            models.UniqueConstraint(
                fields=['owner', 'slug'],
                name='unique_contact_slug_per_owner'
            )
        ]
        indexes = [
            models.Index(fields=['first_name', 'last_name'])
        ]
        verbose_name = 'مخاطب'
        verbose_name_plural = 'مخاطبین'


    # Contact Image Upload Path
def contact_image_upload_path(instance, filename):
    extension = os.path.splitext(filename)[1].lower()

    contact_slug = slugify(
        instance.contact.slug,
        allow_unicode=True
    )

    unique_id = uuid.uuid4().hex[:8]
    date = timezone.localdate().strftime('%Y-%m-%d')

    new_filename = f'{contact_slug}-{unique_id}{extension}'

    return f'contact_images/{date}/{new_filename}'


# Image Model
class Image(models.Model):

    contact = models.ForeignKey(
        Contact,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='مخاطب'
    )

    title = models.CharField(
        max_length=150,
        verbose_name='عنوان'
    )

    image_file = ResizedImageField(
        size=[800, 600],
        quality=85,
        upload_to=contact_image_upload_path,
        blank=True,
        null=True,
        verbose_name='تصویر'
    )

    description = models.TextField(
        blank=True,
        verbose_name='توضیحات'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ایجاد'
    )

    def __str__(self):
        return self.title or f'تصویر {self.id}'

    class Meta:
        verbose_name = 'تصویر مخاطب'
        verbose_name_plural = 'تصاویر مخاطبین'


    # Profile Image Upload Path
def profile_image_upload_path(instance, filename):
    extension = os.path.splitext(filename)[1].lower()
    unique_id = uuid.uuid4().hex[:8]

    return f'profile_images/{instance.user_id}/{unique_id}{extension}'


# Account Model
class Account(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='account',
        verbose_name='کاربر'
    )

    bio = models.TextField(
        blank=True,
        verbose_name='درباره من'
    )

    date_of_birth = models.DateField(
        blank=True,
        null=True,
        verbose_name='تاریخ تولد'
    )

    job = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='شغل'
    )

    photo = ResizedImageField(
        size=[400, 400],
        quality=85,
        upload_to=profile_image_upload_path,
        blank=True,
        null=True,
        verbose_name='تصویر پروفایل'
    )

    def __str__(self):
        return f'پروفایل {self.user}'

    class Meta:
        verbose_name = 'پروفایل کاربر'
        verbose_name_plural = 'پروفایل کاربران'


# Create Account Automatically
@receiver(post_save, sender=User)
def create_user_account(sender, instance, created, **kwargs):
    if created:
        Account.objects.create(user=instance)


        # Delete Contact Image File
@receiver(pre_delete, sender=Image)
def delete_contact_image_file(sender, instance, **kwargs):
    if instance.image_file and instance.image_file.name:
        instance.image_file.delete(save=False)


        # Delete Profile Image File
@receiver(pre_delete, sender=Account)
def delete_profile_image_file(sender, instance, **kwargs):
    if instance.photo and instance.photo.name:
        instance.photo.delete(save=False)
