
from django import template
from django.db.models import Count, Q

from ..models import Contact

register = template.Library()


@register.simple_tag(takes_context=True)
def total_contacts(context):
    request = context.get('request')

    if request and request.user.is_authenticated:
        return Contact.objects.filter(owner=request.user).count()

    return 0


@register.simple_tag(takes_context=True)
def contacts_by_category(context, category):
    request = context.get('request')

    if request and request.user.is_authenticated:
        return Contact.objects.filter(
            owner=request.user,
            category=category
        ).count()

    return 0


@register.simple_tag(takes_context=True)
def contact_categories(context):
    request = context.get('request')

    if request and request.user.is_authenticated:
        return (
            Contact.objects.filter(owner=request.user)
            .values('category')
            .annotate(total=Count('id'))
            .order_by('category')
        )

    return []
