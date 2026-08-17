from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .forms import RegisterForm, LoginForm
from django.contrib.auth import get_user_model

User = get_user_model()

def register_view(request):
    if request.user.is_authenticated:
        return redirect('user_dashboard')  # Redirect authenticated users to dashboard
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                messages.success(request, f"🎉 Registration successful! Welcome {user.first_name}! Please login to access your dashboard.")
                return redirect('login')  # Redirect to login page
            except Exception as e:
                messages.error(request, f"❌ Registration failed: {str(e)}")
        else:
            # If form is not valid, show specific error messages
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, error)
                    else:
                        field_name = form.fields[field].label or field.replace('_', ' ').title()
                        messages.error(request, f"{field_name}: {error}")
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('user_dashboard')  # Redirect authenticated users to dashboard
    
    # Get the next URL if provided, default to user_dashboard
    next_url = request.GET.get('next', 'user_dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"🎉 Welcome back, {user.first_name or user.username}! Ready to predict some movie success?")
            # Redirect to user dashboard or next URL
            return redirect(next_url)
        else:
            messages.error(request, "❌ Invalid username or password. Please try again.")
    else:
        form = LoginForm()
    
    context = {
        'form': form, 
        'next': next_url,
        'show_register_link': True  # Show link to registration
    }
    return render(request, 'users/login.html', context)

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return render(request, 'users/logout.html')

@login_required
def profile_view(request):
    return render(request, 'users/profile.html', {'user': request.user})

@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        # Update user profile
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        try:
            user.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
        except Exception as e:
            messages.error(request, f"Error updating profile: {str(e)}")
    
    return render(request, 'users/profile.html', {'user': request.user, 'edit_mode': True})

@login_required
def user_dashboard_view(request):
    """Enhanced user dashboard with comprehensive statistics and predictions"""
    try:
        from movies.models import Prediction, Movie
        
        # Get user's predictions with related movie data
        predictions = Prediction.objects.filter(user=request.user).select_related('movie').order_by('-date_predicted')
        
        # Calculate user statistics
        total_predictions = predictions.count()
        success_predictions = predictions.filter(status='Success').count()
        flop_predictions = predictions.filter(status='Flop').count()
        
        # Calculate success rate
        success_rate = (success_predictions / total_predictions * 100) if total_predictions > 0 else 0
        
        # Get recent predictions (last 10 for better display)
        recent_predictions = predictions[:10]
        
        # Get user's movies
        user_movies = Movie.objects.filter(prediction__user=request.user).order_by('-id')
        
        # Statistics for dashboard
        dashboard_stats = {
            'total_predictions': total_predictions,
            'success_predictions': success_predictions,
            'flop_predictions': flop_predictions,
            'success_rate': round(success_rate, 1),
            'total_movies': user_movies.count(),
        }
        
    except ImportError:
        # Fallback if movies app is not available
        predictions = []
        recent_predictions = []
        user_movies = []
        dashboard_stats = {
            'total_predictions': 0,
            'success_predictions': 0,
            'flop_predictions': 0,
            'success_rate': 0,
            'total_movies': 0,
        }
    
    context = {
        'user': request.user,
        'predictions': predictions,
        'recent_predictions': recent_predictions,
        'user_movies': user_movies,
        'stats': dashboard_stats,
        # Add data that template expects
        'total_predictions': dashboard_stats['total_predictions'],
        'success_rate': dashboard_stats['success_rate'],
        'accuracy_rate': 95.0,  # ML model accuracy
    }
    
    return render(request, 'users/user_dashboard.html', context)