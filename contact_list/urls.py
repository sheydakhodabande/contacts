
from django.urls import path
from . import views

urlpatterns = [
    # Contact URLs
    path('', views.ContactListView.as_view(), name='contact_list'),
    path('contact/create/', views.contact_create, name='contact_create'),
    path('contact/<slug:slug>/', views.contact_detail, name='contact_detail'),
    path('contact/<slug:slug>/edit/', views.contact_update, name='contact_update'),
    path('contact/<slug:slug>/delete/', views.contact_delete, name='contact_delete'),
    path('search/', views.contact_search, name='contact_search'),

    # User URLs
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),

]
