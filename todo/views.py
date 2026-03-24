# using Session 
'''
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .models import TODO


def is_logined_in(request):
    return request.session.get("logged_in", False) 


def login(request):
    if request.method == "POST":
        username_ = request.POST.get("email")
        password_ = request.POST.get("password")
        
        # if USER.objects.filter(email = email).first():
        #     if USER.objects.filter(password = password).first():
        #         return redirect("dashboard")
        #     else:
        #         render(request, "login.html", {"data": "wrong password"})
        # else:
        #     render(request, "login.html", {"data": "Email not found"})
    # more better 

        username = authenticate(request, username = username_, password = password_)
        
        if username is not None:
            request.session["logged_in"] = True
            request.session["id"] = username.id
            return redirect("dashboard")
        else:
            return render(request, "login.html", {"error" : "Invalid credientials "})
    return render(request, "login.html", {})



def signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        if User.objects.filter(username = username).exists():
            return render(request, "signup.html", {"error": "username already exist try Different one"})
        User.objects.create_user(username = username, password = password )
        return redirect("login")
    return render(request, "signup.html", {})

        
def dashboard(request):
    if not is_logined_in(request):
        return redirect("login")
    user = request.session.get("id" )
    id = User.objects.get(id = user)
    todo = TODO.objects.filter(user = id)
    return render(request, "dashboard.html", {"todo" : todo})

def logout(request):
    request.session.flush()
    return redirect("login")


def createTodo(request):
    if not is_logined_in(request):
        return redirect("login")
    
    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        id = request.session.get("id")
        user = User.objects.get(id = id)
        TODO.objects.create(title = title, description = description, user = user)
        return redirect("dashboard")
    return render(request, "create.html", {})


def updateTodo(request, todo_id):
    if not is_logined_in(request):
        return redirect("login")
    
    userid_ = request.session.get("id")
    userid = User.objects.get(id = userid_)
    if request.method == "POST":
        title_ = request.POST.get("title")
        description_ = request.POST.get("description")
        todo = TODO.objects.filter(id = todo_id, user = userid).first()
        if todo is None:
            return redirect("dashboard")
        todo.title = title_
        todo.description = description_
        todo.save()
        return redirect("dashboard")
    
    todo = TODO.objects.filter(id = todo_id)
    return render(request, "update.html", {"todo": todo, "error": None})


def delete(request, todo_id):
    if not is_logined_in(request):
        return redirect("login")
    Userid_ = request.session.get("id")
    userid = User.objects.get(id = Userid_)
    todo = TODO.objects.filter(id = todo_id, user = userid).first()
    if todo is None:
        return redirect("dashboard")
    todo.delete()
    return redirect("dashboard") 


def completed(request, todo_id):
    if not is_logined_in(request):
        return redirect("dashboard")
    
    userid_ = request.session.get("id")
    userid = User.objects.get(id=userid_)
    todo = TODO.objects.filter(id=todo_id, user=userid).first()
    if todo is None:
        return redirect("dashboard")
    todo.is_completed = True
    todo.save()
    return redirect("dashboard")
'''

# Using JWT
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from .models import TODO


# ── Helper: generate tokens ──────────────────────────────
def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    # print(type(refresh))
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


# ── Helper: check JWT from cookie ────────────────────────
def get_logged_in_user(request):
    token = request.COOKIES.get('access_token')
    if not token:
        return None
    try:
        validated = AccessToken(token)
        # print(validated)
        user_id = validated['user_id']
        return User.objects.get(id=user_id)
    except Exception:
        return None


# ── Login ─────────────────────────────────────────────────
def login(request):
    if request.method == "POST":
        username_ = request.POST.get("email")
        password_ = request.POST.get("password")
        user = authenticate(request, username=username_, password=password_)
        # print(type(user))
        if user is not None:
            tokens = get_tokens_for_user(user)
            # print(tokens)
            response = redirect("dashboard")
            response.set_cookie('access_token', tokens['access'], httponly=True)
            response.set_cookie('refresh_token', tokens['refresh'], httponly=True)
            return response
        else:
            return render(request, "login.html", {"error": "Invalid credentials"})
    return render(request, "login.html", {})


# ── Signup ────────────────────────────────────────────────
def signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        if User.objects.filter(username=username).exists():
            return render(request, "signup.html", {"error": "Username already exists, try a different one"})
        User.objects.create_user(username=username, password=password)
        return redirect("login")
    return render(request, "signup.html", {})


# ── Dashboard ─────────────────────────────────────────────
def dashboard(request):
    user = get_logged_in_user(request)
    if not user:
        return redirect("login")
    todo = TODO.objects.filter(user=user)
    return render(request, "dashboard.html", {"todo": todo})


# ── Logout ────────────────────────────────────────────────
def logout(request):
    response = redirect("login")
    response.delete_cookie('access_token')
    response.delete_cookie('refresh_token')
    return response


# ── Create Todo ───────────────────────────────────────────
def createTodo(request):
    user = get_logged_in_user(request)
    if not user:
        return redirect("login")
    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        TODO.objects.create(title=title, description=description, user=user)
        return redirect("dashboard")
    return render(request, "create.html", {})


# ── Update Todo ───────────────────────────────────────────
def updateTodo(request, todo_id):
    user = get_logged_in_user(request)
    if not user:
        return redirect("login")
    if request.method == "POST":
        title_ = request.POST.get("title")
        description_ = request.POST.get("description")
        todo = TODO.objects.filter(id=todo_id, user=user).first()
        if todo is None:
            return redirect("dashboard")
        todo.title = title_
        todo.description = description_
        todo.save()
        return redirect("dashboard")
    todo = TODO.objects.filter(id=todo_id, user=user).first()
    return render(request, "update.html", {"todo": todo, "error": None})


# ── Delete Todo ───────────────────────────────────────────
def delete(request, todo_id):
    user = get_logged_in_user(request)
    if not user:
        return redirect("login")
    todo = TODO.objects.filter(id=todo_id, user=user).first()
    if todo is None:
        return redirect("dashboard")
    todo.delete()
    return redirect("dashboard")


# ── Completed ─────────────────────────────────────────────
def completed(request, todo_id):
    user = get_logged_in_user(request)
    if not user:
        return redirect("login")
    todo = TODO.objects.filter(id=todo_id, user=user).first()
    if todo is None:
        return redirect("dashboard")
    todo.is_completed = True
    todo.save()
    return redirect("dashboard")

