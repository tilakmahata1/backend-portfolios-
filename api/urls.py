from django.urls import path
from .views import submit_contact, ProjectListView

urlpatterns = [
    path('projects/', ProjectListView.as_view(), name='project-list'),
    path('contact/', submit_contact, name='submit-contact'),
]