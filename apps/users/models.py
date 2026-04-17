from django.db import models
# import the django built-in user blueprint to extend it and create our own user model
from django.contrib.auth.models import AbstractUser, BaseUserManager

# this AbstractUser class is a built-in user model that provides all the basic fields and functionalities for user authentication and management
# it has the following fields: username, password, email, first_name, last_name, is_staff, is_active, is_superuser, groups, permissions, last_login, date_joined


# in order to reuse the built-in User model
# => have access to all the built-in authentication features
# also to passwordhashing and validation, login/logout, and admin access, permissions, sessions, and superusers


# BaseUserManager = base class for creating custom user manager logic
class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")

        email = self.normalize_email(email)

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    # add any additional fields you want here
    username = None
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255)
    image_url = models.URLField(blank=True, null=True)

    # the default USERNAME_FIELD is 'username', but since we are using email as the unique identifier for authentication, we need to set it to 'email'
    USERNAME_FIELD = 'email'

    # This tells Django what extra fields must be asked for when creating a superuser from the command line
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.name


# i used this to take advantage of the built-in auth features
# 1- it takes care of password hashing and vlidation
# 2- it provides built-in views and forms for login, logout, and password management
# 3- it allows us to easily create superusers and manage permissions and groups
    # => what we can do later on is to create different users with different permsissions or access levels on some resources
# 4- it provides built-in support for sessions and authentication backends
    #
