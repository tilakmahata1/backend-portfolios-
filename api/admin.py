
from django.contrib import admin
from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'email',
        'subject',
        'submitted_at',
        'is_read',
    )

    list_display_links = ('name', 'email')

    list_editable = ('is_read',)

    search_fields = (
        'name',
        'email',
        'subject',
        'message',
    )

    list_filter = (
        'is_read',
        'submitted_at',
    )

    readonly_fields = (
        'name',
        'email',
        'subject',
        'message',
        'submitted_at',
    )

    ordering = ('-submitted_at',)

    date_hierarchy = 'submitted_at'

    list_per_page = 20
