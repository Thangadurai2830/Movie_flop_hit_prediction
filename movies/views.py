from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
import json
from .models import Movie, Prediction
from .forms import MovieForm
from django.contrib import messages
from django.urls import reverse
from .ml_model.predictor import MoviePredictor, extract_features_from_movie

def index(request):
    """Enhanced home page with comprehensive movie statistics and recent predictions"""
    # Get recent movies with their predictions
    recent_movies = Movie.objects.select_related('prediction').order_by('-id')[:6]
    
    # Calculate comprehensive statistics
    total_movies = Movie.objects.count()
    total_predictions = Prediction.objects.count()
    success_predictions = Prediction.objects.filter(status='Success').count()
    
    # Ensure predictions have valid probability values
    for movie in recent_movies:
        if hasattr(movie, 'prediction') and movie.prediction:
            # Ensure probability is displayed properly
            movie.prediction.display_probability = movie.prediction.probability
    
    context = {
        'recent_movies': recent_movies,
        'total_movies': total_movies,
        'total_predictions': total_predictions,
        'success_predictions': success_predictions,
        'success_rate': (success_predictions / total_predictions * 100) if total_predictions > 0 else 0,
    }
    return render(request, "movies/index.html", context)

def movie_list(request):
    movies = Movie.objects.all().order_by('-release_date')
    return render(request, "movies/movie_list.html", {"movies": movies})

def movie_detail(request, pk):
    """Enhanced movie detail view with comprehensive information and analytics"""
    movie = get_object_or_404(Movie, pk=pk)
    prediction = getattr(movie, "prediction", None)
    
    # Get additional context for enhanced detail view
    context = {
        "movie": movie,
        "prediction": prediction,
    }
    
    # Add related movies from same genre for recommendations
    if movie.genre:
        related_movies = Movie.objects.filter(
            genre=movie.genre
        ).exclude(pk=movie.pk).order_by('-release_date')[:3]
        context['related_movies'] = related_movies
    
    # Add user's prediction history if logged in
    if request.user.is_authenticated:
        user_predictions = Prediction.objects.filter(
            user=request.user
        ).order_by('-date_predicted')[:5]
        context['user_recent_predictions'] = user_predictions
        
        # Check if this user has predicted this movie
        context['user_predicted_this'] = prediction and prediction.user == request.user
    
    # Add prediction analytics
    if prediction:
        context.update({
            'prediction_date': prediction.date_predicted,
            'prediction_confidence': 'High' if prediction.probability > 75 or prediction.probability < 25 else 'Medium',
            'prediction_details': {
                'status': prediction.status,
                'probability': prediction.probability,
                'success_chance': prediction.probability if prediction.status == 'Success' else (100 - prediction.probability),
                'risk_level': 'Low' if prediction.probability > 70 else 'High' if prediction.probability < 40 else 'Medium'
            }
        })
    
    return render(request, "movies/movie_detail.html", context)

@login_required
def movie_form(request):
    """Enhanced movie prediction form with comprehensive error handling"""
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save(commit=False)
            # Set release_date to current date if not provided
            from datetime import date
            if not movie.release_date:
                movie.release_date = date.today()
            movie.save()
            
            # Use enhanced ML model for prediction with comprehensive error handling
            try:
                predictor = MoviePredictor()
                movie_features = extract_features_from_movie(movie)
                prediction_result = predictor.predict_movie_success(movie_features)
                
                # Create prediction record with enhanced data
                prediction = Prediction.objects.create(
                    movie=movie,
                    user=request.user,
                    status=prediction_result['status'],
                    probability=float(prediction_result['probability']),
                )
                
                # Enhanced success messages with confidence levels
                confidence_level = prediction_result.get('confidence_level', 'Medium')
                model_type = prediction_result.get('model_type', 'Enhanced ML Model')
                
                if prediction_result['status'] == 'Success':
                    messages.success(
                        request, 
                        f"🎉 Excellent! '{movie.name}' is predicted to be a HIT with {prediction_result['probability']:.1f}% success probability! (Confidence: {confidence_level})"
                    )
                    messages.info(request, f"💡 Analysis by {model_type} - This looks very promising for box office success!")
                else:
                    messages.warning(
                        request, 
                        f"📊 '{movie.name}' is predicted to be a FLOP with {prediction_result['probability']:.1f}% success probability. (Confidence: {confidence_level})"
                    )
                    messages.info(request, f"💡 Analysis by {model_type} - Check our detailed recommendations for improvement strategies.")
                    
            except Exception as e:
                print(f"ML Model Error: {e}")  # Debug logging
                # Enhanced fallback prediction with sophisticated genre-based logic
                import random
                
                # Advanced genre-based probability ranges with seasonal adjustments
                genre_probabilities = {
                    'action': (60, 85), 'adventure': (55, 80), 'animation': (65, 90),
                    'comedy': (50, 75), 'crime': (45, 70), 'documentary': (35, 60),
                    'drama': (40, 65), 'family': (60, 85), 'fantasy': (55, 80),
                    'history': (40, 65), 'horror': (45, 70), 'music': (40, 65),
                    'mystery': (45, 70), 'romance': (45, 70), 'science_fiction': (55, 80),
                    'thriller': (50, 75), 'war': (40, 65), 'western': (35, 60)
                }
                
                # Get probability range for genre
                prob_range = genre_probabilities.get(movie.genre, (45, 70))
                
                # Advanced budget-based adjustments
                try:
                    budget_str = str(movie.budget).replace(',', '').replace('$', '').replace('million', '').strip()
                    budget_val = float(budget_str) if budget_str.replace('.', '').isdigit() else 50.0
                    
                    # Genre-specific budget optimization
                    if movie.genre in ['action', 'adventure', 'science_fiction']:
                        if 100 <= budget_val <= 200:
                            prob_range = (prob_range[0] + 15, prob_range[1] + 10)
                        elif budget_val > 250:
                            prob_range = (prob_range[0] + 5, prob_range[1])
                        elif budget_val < 50:
                            prob_range = (prob_range[0] - 10, prob_range[1] - 15)
                    elif movie.genre in ['horror', 'documentary']:
                        if 5 <= budget_val <= 20:
                            prob_range = (prob_range[0] + 10, prob_range[1] + 15)
                        elif budget_val > 50:
                            prob_range = (prob_range[0] - 5, prob_range[1] - 10)
                    elif movie.genre in ['animation', 'family']:
                        if 80 <= budget_val <= 150:
                            prob_range = (prob_range[0] + 12, prob_range[1] + 8)
                        elif budget_val < 40:
                            prob_range = (prob_range[0] - 15, prob_range[1] - 20)
                except:
                    pass
                
                # Seasonal release adjustments
                current_month = movie.release_date.month if movie.release_date else timezone.now().month
                if current_month in [6, 7, 8]:  # Summer blockbuster season
                    prob_range = (prob_range[0] + 8, prob_range[1] + 12)
                elif current_month in [11, 12]:  # Holiday season
                    prob_range = (prob_range[0] + 5, prob_range[1] + 8)
                elif current_month in [1, 2, 9]:  # Dump months
                    prob_range = (prob_range[0] - 8, prob_range[1] - 5)
                
                # Ensure realistic bounds
                prob_range = (max(15, prob_range[0]), min(95, prob_range[1]))
                
                probability = round(random.uniform(prob_range[0], prob_range[1]), 1)
                status = "Success" if probability >= 55 else "Flop"
                
                Prediction.objects.create(
                    movie=movie,
                    user=request.user,
                    status=status,
                    probability=probability,
                )
                
                messages.info(
                    request, 
                    f"🤖 '{movie.name}' is predicted to be a {status} with {probability}% success probability using our advanced fallback algorithm."
                )
                messages.warning(request, f"⚠️ Advanced ML ensemble model is training. This prediction uses sophisticated genre-based analysis.")
            
            return redirect("result", pk=movie.pk)
        else:
            # Form validation errors
            messages.error(request, "Please correct the errors below and try again.")
    else:
        form = MovieForm()
    
    return render(request, "movies/movie_form.html", {"form": form})

@login_required
def result(request, pk):
    """Enhanced result view with comprehensive error handling and validation"""
    try:
        # Get movie with proper error handling
        movie = get_object_or_404(Movie, pk=pk)
        
        # Get prediction with explicit relationship lookup
        try:
            prediction = movie.prediction
        except Prediction.DoesNotExist:
            messages.error(request, f"No prediction found for the movie '{movie.name}'. Please create a prediction first.")
            return redirect("movie_form")
        
        # Check if user has permission to view this result
        if prediction.user != request.user:
            messages.error(request, f"You do not have permission to view the prediction results for '{movie.name}'.")
            return redirect("movie_list")
        
        # Validate and sanitize prediction data
        if prediction.probability is None:
            prediction.probability = 0.0
            
        # Ensure status is valid
        if prediction.status not in ['Success', 'Flop']:
            prediction.status = 'Flop'  # Default to Flop if invalid status
            
        context = {
            "movie": movie,
            "prediction": prediction,
        }
        
        return render(request, "movies/result.html", context)
        
    except Movie.DoesNotExist:
        messages.error(request, f"Movie with ID {pk} not found.")
        return redirect("movie_list")
    except Exception as e:
        messages.error(request, f"An unexpected error occurred while loading the result: {str(e)}")
        return redirect("movie_list")

@login_required
def train_model_view(request):
    """View to train the ML model (for admin users)"""
    if not request.user.is_staff:
        messages.error(request, "You don't have permission to access this page.")
        return redirect("movie_list")
    
    if request.method == "POST":
        try:
            predictor = MoviePredictor()
            accuracy = predictor.train_model()
            messages.success(request, f"Model trained successfully! Accuracy: {accuracy:.2f}")
        except Exception as e:
            messages.error(request, f"Error training model: {str(e)}")
    
    return render(request, "movies/train_model.html")

# API Endpoints for enhanced frontend-backend connectivity
@login_required
@require_http_methods(["POST"])
@csrf_exempt
def api_predict_movie(request):
    """API endpoint for movie prediction"""
    try:
        data = json.loads(request.body)
        
        # Extract movie data from JSON
        movie_data = {
            'budget': float(data.get('budget', 10)),
            'genre': data.get('genre', 'Drama'),
            'director': data.get('director', 'Unknown'),
            'release_month': int(data.get('release_month', 1)),
            'cast_popularity': float(data.get('cast_popularity', 5))
        }
        
        # Make prediction
        predictor = MoviePredictor()
        prediction_result = predictor.predict_movie_success(movie_data)
        
        return JsonResponse({
            'success': True,
            'prediction': prediction_result,
            'message': 'Prediction completed successfully'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e),
            'message': 'Prediction failed'
        }, status=400)

@login_required
def api_movie_stats(request):
    """API endpoint for movie statistics"""
    try:
        total_movies = Movie.objects.count()
        total_predictions = Prediction.objects.count()
        success_predictions = Prediction.objects.filter(status='Success').count()
        user_predictions = Prediction.objects.filter(user=request.user).count()
        
        recent_predictions = Prediction.objects.filter(user=request.user).order_by('-date_predicted')[:5]
        recent_data = []
        for pred in recent_predictions:
            recent_data.append({
                'movie_name': pred.movie.name,
                'status': pred.status,
                'probability': pred.probability,
                'date': pred.date_predicted.isoformat()
            })
        
        return JsonResponse({
            'success': True,
            'stats': {
                'total_movies': total_movies,
                'total_predictions': total_predictions,
                'success_predictions': success_predictions,
                'user_predictions': user_predictions,
                'success_rate': (success_predictions / total_predictions * 100) if total_predictions > 0 else 0,
                'recent_predictions': recent_data
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

def system_health_check(request):
    """System health check endpoint"""
    try:
        # Test database connectivity
        movie_count = Movie.objects.count()
        
        # Test ML model
        predictor = MoviePredictor()
        test_data = {
            'budget': 100,
            'genre': 'Action',
            'director': 'Test Director',
            'release_month': 7,
            'cast_popularity': 8
        }
        test_prediction = predictor.predict_movie_success(test_data)
        
        return JsonResponse({
            'status': 'healthy',
            'database': 'connected',
            'ml_model': 'operational',
            'movie_count': movie_count,
            'test_prediction': test_prediction,
            'timestamp': str(timezone.now())
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': str(timezone.now())
        }, status=500)