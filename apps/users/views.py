# user to convert the incoming JSON request body into dictionary
import json

# these are built-in django auth tools that i will be using
from django.contrib.auth import authenticate, get_user_model, login, logout
# authenticate: checks the credentials
# get_user_model: to get the active user model, better that importing it directly since if we change it we will get the correct one
# login: used to create the login session for the user where django will create the session on the server and sends a session cookie to the client
# logout: to delete the session give to the user (so upon new request the session sent by the browser will be invalid)

# this is used to return json response back to the user
from django.http import JsonResponse

# this is used to disable the CSRF protection for the built views
from django.views.decorators.csrf import csrf_exempt

# here I am getting the user model
User = get_user_model()


# Django will no require the CSRF token for the endpoint calling this view
@csrf_exempt
def register_user(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method is allowed"}, status=405)

    try:
        data = json.loads(request.body)

        name = data.get("name")
        email = data.get("email")
        password = data.get("password")
        # imageURL
        image_url = data.get("imageUrl")

        if not name or not email or not password:
            return JsonResponse({"error": "name, email, and password are required"}, status=400)

        if User.objects.filter(email=email).exists():
            return JsonResponse({"error": "User with this email already exists"}, status=400)

            # create_user() is a built-in helper that does important things automatically:

            # hashes the password
            # creates the user correctly for Django auth
        user = User.objects.create_user(
            email=email,
            password=password,
            name=name,
            image_url=image_url
        )

        return JsonResponse({"message": "User registered successfully",
                             "user": {
                                 "id": user.id,
                                 "name": user.name,
                                 "image_url": user.image_url,
                                 "email": user.email,
                             }}, status=201)

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)


@csrf_exempt
def login_user(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method is allowed"}, status=405)

    try:
        data = json.loads(request.body)
        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return JsonResponse({"error": "email and password are required"}, status=400)

        user_exists = User.objects.filter(email=email).exists()

        if not user_exists:
            return JsonResponse({"error": "User does not exist"}, status=404)


        #  looks up the user, checks the hashed password, returns the user if valid, returns None if invalid
        user = authenticate(request=request, email=email, password=password)

        if user is None:
            return JsonResponse({"error": "Invalid credentials"}, status=401)

        # creates a server-side sessionstores the user ID in that session, sends a session cookie to the client
        login(request=request, user=user)

        return JsonResponse({
            "message": "Login successful",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "imageUrl": user.image_url,
            }
        }, status=200)
    
        # the session information itself is not in this JSON body.
        # The actual login state is carried in the session cookie that Django sends automatically.

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)


@csrf_exempt
def logout_user(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method is allowed"})

    logout(request=request)
    return JsonResponse({"message": "Logout successful"}, status=200)

    # clears the current session
    # removes authenticated state

    # In Express JWT apps, logout often means:

    # delete refresh token from DB
    # clear cookie
    # blacklist token
    # or just let access token expire


def current_user(request):
    # This checks whether Django already recognizes the user from the session.
    if not request.user.is_authenticated:
        return JsonResponse({"error": "User is not authenticated"}, status=401)
    user = request.user

    return JsonResponse(
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "imageUrl": user.image_url,
        },
        status=200
    )


# how thing work when it come to authentication in Django: middleware and sessions
# 1- when the user logs in, Django creates a session on the server and sends a session cookie to the client
# 2- on subsequent requests, the client sends the session cookie back to the server
# 3- Django's authentication middleware checks the session cookie, retrieves the session data from the server, and sets request.user (so when we check request.user.is_authenticated, it will return True) to the authenticated user if the session is valid

# and all of the above are defualt behaviors of Django so we dont need to manually send the token back and forth like we do in Express
# no need to apply a middleware that fetchs the header and check if the token is valid 
# here Django behind the scenes will apply the middlware protcetion and update the value of the (is_authenticated) property of the user object that we can access through (request.user) in our views
