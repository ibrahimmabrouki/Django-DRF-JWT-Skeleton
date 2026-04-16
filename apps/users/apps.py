from django.apps import AppConfig


class UsersConfig(AppConfig):
    # in every model where i dont have a default primary key field, i need to add this line to tell Django to use BigAutoField as the default primary key field type
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.users'
