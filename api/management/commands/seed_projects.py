"""
Management command to seed the database with initial project data.
Run: python manage.py seed_projects
"""
import os
from django.core.management.base import BaseCommand
from api.models import Project


class Command(BaseCommand):
    help = 'Seeds the database with sample portfolio projects'

    def handle(self, *args, **kwargs):
        if Project.objects.exists():
            self.stdout.write(self.style.WARNING('Projects already exist — skipping seed.'))
            return

        projects = [
            {
                'title': 'PrimeRoot Education Platform',
                'description': (
                    'A full-featured educational website built for PrimeRoot, offering course listings, '
                    'student enrollment, and an admin dashboard. Designed for a seamless learning experience '
                    'across all devices.'
                ),
                'tech_stack': ['HTML5', 'CSS3', 'JavaScript', 'Django', 'PostgreSQL'],
                'live_url': 'https://primeroot.edu.np',
                'github_url': '',  # TODO: Replace with actual GitHub URL
                'image_url': '',   # TODO: Replace with actual screenshot URL
                'featured': True,
                'order': 1,
            },
            {
                'title': 'Personal Portfolio Website',
                'description': (
                    'A modern, animated developer portfolio built with React + Vite and Django REST API. '
                    'Features smooth scroll animations, a contact form, and dynamic project loading.'
                ),
                'tech_stack': ['React', 'Vite', 'Tailwind CSS', 'Framer Motion', 'Django', 'DRF'],
                'live_url': '',    # TODO: Replace with your deployed URL
                'github_url': '', # TODO: Replace with actual GitHub URL
                'image_url': '',
                'featured': True,
                'order': 2,
            },
            {
                'title': 'E-Commerce Store',  # TODO: Replace with your actual project
                'description': (
                    'A responsive e-commerce web application with product listings, cart functionality, '
                    'and secure checkout. Includes an admin panel for inventory management.'
                ),
                'tech_stack': ['React', 'Node.js', 'MongoDB', 'Tailwind CSS'],
                'live_url': '',
                'github_url': '',
                'image_url': '',
                'featured': False,
                'order': 3,
            },
        ]

        for data in projects:
            Project.objects.create(**data)

        self.stdout.write(self.style.SUCCESS(f'Successfully seeded {len(projects)} projects.'))
