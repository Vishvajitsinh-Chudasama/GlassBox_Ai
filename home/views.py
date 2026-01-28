from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import UserDetail, HealthInteraction
from .utils.langgraph_flow import health_app


def signup_view(request):
    """User signup/registration view"""
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        age = request.POST.get('age')
        gender = request.POST.get('gender')

        # Validate passwords match
        if password != password_confirm:
            messages.error(request, "Passwords do not match!")
            return redirect('signup')

        # Check if username exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return redirect('signup')

        # Check if email exists
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists!")
            return redirect('signup')

        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # Create user detail
        UserDetail.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            age=int(age),
            gender=gender
        )

        messages.success(request, "Account created successfully! Please login.")
        return redirect('login')

    return render(request, 'signup.html')


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {username}!")
            return redirect('index')
        else:
            messages.error(request, "Invalid username or password!")
            return redirect('login')

    return render(request, 'login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, "Logged out successfully!")
    return redirect('login')


@login_required(login_url='login')
def index(request):
    """Health query input page"""
    user_detail = UserDetail.objects.filter(email=request.user.email).first()
    context = {
        'user_detail': user_detail
    }
    return render(request, "index.html", context)


@login_required(login_url='login')
def result(request):
    """Result page after form submission"""
    if request.method == "POST":
        age = request.POST.get("age", "")
        gender = request.POST.get("gender", "")
        history = request.POST.get("history", "")
        problem = request.POST.get("problem", "")
        
        user_detail = UserDetail.objects.filter(email=request.user.email).first()

        user_data = f"""
        Age: {age}
        Gender: {gender}
        History: {history}
        Problem: {problem}
        """

        output = health_app.invoke({
            "user_data": user_data
        })

        result = output["final_response"]
        raw_response = output.get("raw_response", "")
        intent = output.get("intent", "general")

        # Save interaction to database
        if user_detail:
            HealthInteraction.objects.create(
                user=user_detail,
                user_input=problem,
                intent=intent,
                raw_response=raw_response,
                final_response=result
            )

        context = {
            'result': result,
            'user_detail': user_detail,
            'problem': problem,
            'intent': intent
        }
        return render(request, "result.html", context)
    
    return redirect('index')


@login_required(login_url='login')
def log(request):
    """View user's health interaction history"""
    user_detail = UserDetail.objects.filter(email=request.user.email).first()
    
    if user_detail:
        interactions = HealthInteraction.objects.filter(user=user_detail).order_by('-created_at')
    else:
        interactions = []
    
    context = {
        'interactions': interactions,
        'user_detail': user_detail
    }
    return render(request, 'log.html', context)


def home(request):
    """Landing/home page - redirects if already logged in"""
    if request.user.is_authenticated:
        return redirect('index')
    return render(request, "home.html")