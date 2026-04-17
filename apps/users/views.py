from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserSerializer,
    LogoutSerializer,
    RefreshTokenSerializer,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        # instantiate serializer with incoming data
        # This creates the serializer object and gives it incoming request data.
        serializer = RegisterSerializer(data=request.data)

        # DRF checks:
        # is password a string?
        # is it long enough?
        # is imageUrl a valid URL?
        # are required fields present?
        # the it calls the custom validate method in the serializer for any additional validation logic.
        # then if everything is valid, DRF will store the cleaned data inside serializer.validated_data and we can call serializer.save() to create the user.
        serializer.is_valid(raise_exception=True)

        # Because this is a create operation, DRF calls your:
        # def create(self, validated_data):
        # then inside that method, you create the user using your custom manager and return the user object.
        user = serializer.save()

        return Response(
            {
                "message": "User registered successfully",
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        # LoginSerializer itself does not generate JWT tokens.
        # It only validates credentials and gives you the authenticated user.
        serializer = LoginSerializer(
            data=request.data, context={"request": request})
        # sending the request inside the context for the sake of the authenticate() function inside the serializer which may need it for certain authentication backends.
        serializer.is_valid(raise_exception=True)

        # here we access the authenticated user object that the serializer attached to the validated data.
        # attrs["user"] = user

        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)

        # =>So serializer job = validate login
        # =>view job = create tokens and return response
        return Response(
            {
                "message": "Login successful",
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    # permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        refresh_token = serializer.validated_data["refresh"]
        token = RefreshToken(refresh_token)
        token.blacklist()

        return Response(
            {"message": "Logout successful"},
            status=status.HTTP_200_OK,
        )


class RefreshTokenView(APIView):
    def post(self, request):
        serializer = RefreshTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        refresh_token = serializer.validated_data["refresh"]
        token = RefreshToken(refresh_token)

        return Response(
            {
                "access": str(token.access_token),
            },
            status=status.HTTP_200_OK
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)
