from django.apps import AppConfig


class AdServicesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.ad_services'
    verbose_name = 'Ad Services'
    
    def ready(self):
        try:
            import apps.ad_services.signals
        except ImportError:
            pass 