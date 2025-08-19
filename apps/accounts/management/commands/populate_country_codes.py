from django.core.management.base import BaseCommand
from utils.country_codes import get_all_country_codes


class Command(BaseCommand):
    help = 'Populate or display country codes information'

    def add_arguments(self, parser):
        parser.add_argument(
            '--display',
            action='store_true',
            help='Display all country codes',
        )
        parser.add_argument(
            '--count',
            action='store_true',
            help='Show total count of country codes',
        )

    def handle(self, *args, **options):
        country_codes = get_all_country_codes()
        
        if options['count']:
            self.stdout.write(
                self.style.SUCCESS(f'Total country codes: {len(country_codes)}')
            )
            return
        
        if options['display']:
            self.stdout.write(
                self.style.SUCCESS('Available country codes:')
            )
            for country in country_codes:
                self.stdout.write(
                    f"  {country['code']} - {country['name']} ({country['iso']})"
                )
            return
        
        # Default: show summary
        self.stdout.write(
            self.style.SUCCESS(f'Country codes utility loaded with {len(country_codes)} countries')
        )
        self.stdout.write(
            'Use --display to see all codes or --count for total count'
        ) 