from django.apps import AppConfig


class AdAccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.ad_accounts'
    verbose_name = 'Ad Accounts'
    
    def ready(self):
        try:
            import apps.ad_accounts.signals
        except ImportError:
            pass 