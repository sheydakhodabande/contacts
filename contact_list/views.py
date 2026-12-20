
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.db.models import Q
from django.views.generic import ListView
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin

from .models import Contact, Account
from .forms import (
    ContactForm,
    ImageFormSet,
    SearchForm,
    UserRegForm,
    UserEditForm,
    AccountEditForm,
)


# Contact List View
class ContactListView(LoginRequiredMixin, ListView):
    model = Contact
    paginate_by = 3
    template_name = 'contact_list/contact_list.html'
    context_object_name = 'contacts'

    def get_queryset(self):
        return Contact.objects.filter(
            owner=self.request.user
        )


# Contact Detail View
@login_required
def contact_detail(request, slug):
    contact = get_object_or_404(
        Contact.objects.prefetch_related('images'),
        slug=slug,
        owner=request.user
    )

    return render(
        request,
        'contact_list/contact_detail.html',
        {'contact': contact}
    )


# Contact Create View
@login_required
def contact_create(request):
    contact = Contact(owner=request.user)

    if request.method == 'POST':
        form = ContactForm(request.POST)
        formset = ImageFormSet(
            request.POST,
            request.FILES,
            instance=contact
        )

        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                contact = form.save(commit=False)
                contact.owner = request.user
                contact.save()

                formset.instance = contact
                formset.save()

                return redirect('contact_list')

    else:
        form = ContactForm()
        formset = ImageFormSet(instance=contact)

    return render(
        request,
        'contact_list/contact_form.html',
        {
            'form': form,
            'formset': formset,
            'title': 'افزودن مخاطب',
        }
    )


        # Contact Update View
@login_required
def contact_update(request, slug):
    contact = get_object_or_404(
        Contact,
        slug=slug,
        owner=request.user
    )

    if request.method == 'POST':
        form = ContactForm(
            request.POST,
            instance=contact
        )

        formset = ImageFormSet(
            request.POST,
            request.FILES,
            instance=contact
        )

        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                form.save()
                formset.save()

            return redirect(
                'contact_detail',
                slug=contact.slug
            )

    else:
        form = ContactForm(instance=contact)
        formset = ImageFormSet(instance=contact)

    return render(
        request,
        'contact_list/contact_form.html',
        {
            'form': form,
            'formset': formset,
            'contact': contact,
            'title': 'ویرایش مخاطب',
        }
    )


        # Contact Delete View
@login_required
def contact_delete(request, slug):
    contact = get_object_or_404(
        Contact,
        slug=slug,
        owner=request.user
    )

    if request.method == 'POST':
        contact.delete()
        return redirect('contact_list')

    return render(
        request,
        'contact_list/contact_confirm_delete.html',
        {'contact': contact}
    )


# Contact Search View
@login_required
def contact_search(request):
    form = SearchForm(request.GET or None)
    query = ''

    contacts = Contact.objects.filter(
        owner=request.user
    )

    if form.is_valid():
        query = form.cleaned_data['query'].strip()

        if query:
            contacts = contacts.filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(phone_number__icontains=query) |
                Q(images__title__icontains=query)
            ).distinct()

    context = {
        'form': form,
        'contacts': contacts,
        'query': query,
    }

    return render(
        request,
        'contact_list/contact_search.html',
        context
    )


        # User Registration View
def register(request):
    if request.method == 'POST':
        form = UserRegForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect('contact_list')

    else:
        form = UserRegForm()

    return render(
        request,
        'registration/register.html',
        {'form': form}
    )


    # User Profile View
@login_required
def profile(request):
    account, created = Account.objects.get_or_create(
        user=request.user
    )

    context = {
        'user': request.user,
        'account': account,
    }

    return render(
        request,
        'registration/profile.html',
        context
    )


# User Profile Edit View
@login_required
def edit_profile(request):
    account, created = Account.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        user_form = UserEditForm(
            request.POST,
            instance=request.user
        )

        account_form = AccountEditForm(
            request.POST,
            request.FILES,
            instance=account
        )

        if user_form.is_valid() and account_form.is_valid():
            user_form.save()
            account_form.save()

            return redirect('profile')

    else:
        user_form = UserEditForm(
            instance=request.user
        )

        account_form = AccountEditForm(
            instance=account
        )

    context = {
        'user_form': user_form,
        'account_form': account_form,
    }

    return render(
        request,
        'registration/edit_profile.html',
        context
    )
