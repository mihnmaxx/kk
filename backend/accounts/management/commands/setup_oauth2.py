"""
Management command to setup OAuth2 application.
"""

from django.core.management.base import BaseCommand
from oauth2_provider.models import Application


class Command(BaseCommand):
    help = 'Setup OAuth2 application for API authentication'

    def handle(self, *args, **options):
        # Create or get default OAuth2 application
        application, created = Application.objects.get_or_create(
            name='Default',
            defaults={
                'client_type': Application.CLIENT_PUBLIC,
                'authorization_grant_type': Application.GRANT_PASSWORD,
                'client_id': 'kaydence-kaiser-client',
                'client_secret': '',  # Public client doesn't need secret
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created OAuth2 application: {application.name}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'OAuth2 application already exists: {application.name}')
            )
        
        self.stdout.write(f'Client ID: {application.client_id}')
        self.stdout.write(f'Client Type: {application.get_client_type_display()}')
        self.stdout.write(f'Grant Type: {application.get_authorization_grant_type_display()}')
