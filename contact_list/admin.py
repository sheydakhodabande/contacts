
from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html

from .models import Contact, Image, Account


# Contact Image Inline
class ImageInline(admin.TabularInline):
    model = Image
    extra = 0

    fields = (
        'title',
        'image_file',
        'description',
        'created_at',
    )

    readonly_fields = ('created_at',)


    # Contact Admin
@admin.register(Contact)
class ContactsAdmin(admin.ModelAdmin):

    list_display = (
        'first_name',
        'last_name',
        'phone_number',
        'category',
        'owner',
        'image_count',
        'created_at',
        'updated_at',
    )

    list_filter = (
        'category',
        'created_at',
        'updated_at',
    )

    search_fields = (
        'first_name',
        'last_name',
        'phone_number',
        'owner__username',
        'images__title',
    )

    date_hierarchy = 'created_at'

    list_display_links = (
        'first_name',
        'last_name',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    inlines = [ImageInline]

    ordering = ('-created_at',)

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.annotate(
            total_images=Count('images')
        )

    @admin.display(
        description='تعداد تصاویر',
        ordering='total_images'
    )
    def image_count(self, obj):
        return obj.total_images


    # Image Admin
@admin.register(Image)
class ImageAdminPanel(admin.ModelAdmin):

    list_display = (
        'title',
        'contact',
        'created_at',
        'image_preview',
    )

    list_filter = (
        'created_at',
    )

    search_fields = (
        'title',
        'contact__first_name',
        'contact__last_name',
        'contact__owner__username',
    )

    readonly_fields = (
        'created_at',
        'image_preview',
    )

    ordering = ('-created_at',)

    @admin.display(description='پیش‌نمایش تصویر')
    def image_preview(self, obj):
        if obj.image_file:
            return format_html(
                '<img src="{}" width="80" height="60" '
                'style="object-fit:cover;border-radius:8px;" />',
                obj.image_file.url
            )

        return 'بدون تصویر'


    # Account Admin
@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'job',
        'date_of_birth',
        'has_photo',
    )

    search_fields = (
        'user__username',
        'user__first_name',
        'user__last_name',
        'job',
    )

    list_filter = (
        'date_of_birth',
    )

    readonly_fields = ('has_photo',)

    @admin.display(description='دارای تصویر')
    def has_photo(self, obj):
        return bool(obj.photo)
