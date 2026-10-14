from django.urls import path
from . import views

urlpatterns = [
    path('', views.ContactListView.as_view(), name='contact_list'),
    path('contact/create/', views.contact_create, name='contact_create'),
    path('contact/<slug:slug>/', views.contact_detail, name='contact_detail'),
    path('search/', views.contact_search, name='contact_search'),
            ]