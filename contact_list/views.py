from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.views.generic import ListView
from .models import Contact
from .forms import ContactForm, SearchForm

class ContactListView(ListView):
    paginate_by = 3
    queryset = Contact.objects.all()
    template_name = 'contact_list/contact_list.html'
    context_object_name = 'contacts'


def contact_detail(request, slug):

    contact = get_object_or_404(Contact, slug=slug)

    return render(request,
'contact_list/contact_detail.html',
{'contact': contact}
)


def contact_create(request):

    if request.method == 'POST':
        form = ContactForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('contact_list')

    else:
        form = ContactForm()

    return render(request,
        'contact_list/contact_form.html',
        {'form': form}
    )


def contact_search(request):
    query = request.GET.get('query', '').strip()
    contacts = Contact.objects.none()
    form = SearchForm(request.GET or None)

    if query:
        contacts = Contact.objects.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(phone_number__icontains=query)
        )

    context = {
        'form': form,
        'contacts': contacts,
        'query': query
    }

    return render(
        request,
        'contact_list/contact_search.html',
        context
    )
