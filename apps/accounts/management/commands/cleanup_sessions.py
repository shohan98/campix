from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.accounts.services import cleanup_expired_sessions


class Command(BaseCommand):
    help = 'Clean up expired user sessions'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be cleaned up without actually doing it',
        )
    
    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        if dry_run:
            self.stdout.write('DRY RUN MODE - No sessions will be actually cleaned up')
        
        self.stdout.write('Starting session cleanup...')
        
        # Get count of expired sessions
        from apps.accounts.models import UserSession
        
        expired_sessions = UserSession.objects.filter(
            is_active=True,
            expires_at__lt=timezone.now()
        )
        
        expired_count = expired_sessions.count()
        
        if expired_count == 0:
            self.stdout.write(
                self.style.SUCCESS('No expired sessions found.')
            )
            return
        
        self.stdout.write(f'Found {expired_count} expired sessions')
        
        if dry_run:
            # Show details of what would be cleaned up
            for session in expired_sessions[:10]:  # Show first 10
                self.stdout.write(
                    f'  - {session.user.email} ({session.browser}) - '
                    f'Expired: {session.expires_at}'
                )
            if expired_count > 10:
                self.stdout.write(f'  ... and {expired_count - 10} more sessions')
        else:
            # Actually clean up the sessions
            cleaned_count = cleanup_expired_sessions()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully cleaned up {cleaned_count} expired sessions.'
                )
            ) 