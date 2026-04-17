from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate

# This gets the active user model safely.
User = get_user_model()


# This serializer is for registration.
class RegisterSerializer(serializers.ModelSerializer):
    # write_only=True means it can be sent in requests but won’t be returned in responses
    # min_length=6 adds validation
    password = serializers.CharField(write_only=True, min_length=6)
    confirmPassword = serializers.CharField(write_only=True)
    email = serializers.EmailField()

    # This is the bridge between frontend naming and backend naming.
    # the serializer field is called imageUrl, but internally it maps to the model field image_url
    imageUrl = serializers.URLField(
        source="image_url",
        required=False,
        allow_null=True,
        allow_blank=True
    )

    # Meta is a special inner class used by Django and DRF for configuration.
    # This tells DRF which model and fields this serializer uses.
    class Meta:
        # “settings for this serializer”
        # DRF reads it automatically.
        model = User
        # This serializer is tied to the User model. note that we extended the RegisterSerializer from serializers.ModelSerializer, which is a DRF class that provides a lot of built-in functionality for working with Django models.
        fields = ["id", "name", "email", "password",
                  "confirmPassword", "imageUrl"]
        # DRF will consider these fields when:
        # validating input
        # generating output

    # Like in Python classes generally, self means the current instance of the serializer object.

    def validate(self, attrs):
        # attrs is a dictionary of already-parsed validated field values.
        # It contains the incoming data after field-level processing.
        password = attrs.get("password")
        confirmPassword = attrs.get("confirmPassword")

        if password != confirmPassword:
            raise serializers.ValidationError(
                {"confirmPassword": "Passwords do not match"})
        attrs.pop("confirmPassword")
        return attrs

    # This defines what happens when serializer.save() is called.
    def create(self, validated_data):
        # It uses the custom manager and hashes the password correctly.
        return User.objects.create_user(**validated_data)


# Why Serializer and not ModelSerializer?
# Because login does not directly create or update a model record.
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    # Again, this is object-level validation involving multiple fields.
    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")

        user = authenticate(
            # Serializer context is extra information passed into the serializer from the view.
            # example: serializer = LoginSerializer(data=request.data, context={"request": request})
            # That means inside the serializer, self.context contains:

            # why? Some authentication backends need the request object.
            request=self.context.get("request"),
            email=email,
            password=password
        )

        if not user:
            raise serializers.ValidationError("Invalid email or password")

        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")

        # Adds the authenticated user object into the validated data.
        # So after validation, the serializer contains the actual user object.
        attrs["user"] = user
        # the above is useful since later in the view, we can access serializer.validated_data["user"] to get the authenticated user and generate tokens for them.

        # Returns the validated data including the attached user.
        return attrs


# This serializer is used for outputting user data.
# Usually for responses like:
# after login
# current user endpoint
# profile endpoint
class UserSerializer(serializers.ModelSerializer):
    # backend image_url to frontend imageUrl
    imageUrl = serializers.URLField(source="image_url", allow_null=True)

    class Meta:
        # This serializer exposes these user fields in the API response.
        # It explicitly controls what is returned.
        model = User
        fields = ["id", "name", "email", "imageUrl"]

# Logout often does not create a model record, so plain Serializer is appropriate.
class LogoutSerializer(serializers.Serializer):
    # Logout expects a string field named refresh.
    # Usually this is the refresh token sent by the client.
    refresh = serializers.CharField()
    # So this serializer validates that the request contains the refresh token string.

class RefreshTokenSerializer(serializers.Serializer):
    refresh = serializers.CharField()



# Register serializer

# Equivalent to:

# validating request body
# checking password === confirmPassword
# mapping frontend field names
# creating user with hashed password
# Login serializer

# Equivalent to:

# validating email/password body
# finding user
# checking hashed password
# attaching user for next step
# User serializer

# Equivalent to:

# shaping the user object for response JSON
# Logout serializer

# Equivalent to:

# validating that request includes refresh token

# So DRF serializers are like a combination of:

# request validator
# request parser
# response formatter
# sometimes object creator/updater