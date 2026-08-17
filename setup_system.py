#!/usr/bin/env python
"""
Movie Prediction System - Quick Setup and Test Script
Run this script to initialize the system and create test data
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

def setup_django():
    """Initialize Django settings"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'movie_predictor.settings')
    django.setup()

def create_test_user():
    """Create a test user for demonstration"""
    from django.contrib.auth import get_user_model
    
    User = get_user_model()
    
    # Create test user if doesn't exist
    if not User.objects.filter(username='testuser').exists():
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        print("✓ Test user created: username='testuser', password='testpass123'")
    else:
        print("✓ Test user already exists")

def create_test_movies():
    """Create sample movie data for testing"""
    from movies.models import Movie
    from datetime import date
    
    sample_movies = [
        {
            'name': 'Super Hero Adventure',
            'genre': 'action',
            'budget': '150.0',
            'description': 'An epic superhero movie with amazing special effects',
            'release_date': date(2024, 6, 15)
        },
        {
            'name': 'Romantic Comedy',
            'genre': 'comedy',
            'budget': '25.0',
            'description': 'A heartwarming romantic comedy',
            'release_date': date(2024, 7, 20)
        },
        {
            'name': 'Horror Night',
            'genre': 'horror',
            'budget': '5.0',
            'description': 'A spine-chilling horror thriller',
            'release_date': date(2024, 10, 31)
        },
        {
            'name': 'Animated Adventure',
            'genre': 'animation',
            'budget': '80.0',
            'description': 'A family-friendly animated adventure',
            'release_date': date(2024, 12, 25)
        }
    ]
    
    created_count = 0
    for movie_data in sample_movies:
        if not Movie.objects.filter(name=movie_data['name']).exists():
            Movie.objects.create(**movie_data)
            created_count += 1
    
    print(f"✓ {created_count} sample movies created")

def run_system_checks():
    """Run Django system checks"""
    print("Running system checks...")
    try:
        execute_from_command_line(['manage.py', 'check'])
        print("✓ System checks passed")
    except Exception as e:
        print(f"✗ System check failed: {e}")

def test_system_functionality():
    """Test core system functionality"""
    print("Testing system functionality...")
    
    try:
        from movies.models import Movie
        from movies.ml_model.predictor import MoviePredictor, extract_features_from_movie
        from datetime import date
        
        # Test movie creation and prediction
        test_movie = Movie.objects.create(
            name="Test Action Movie",
            genre="action",
            budget="100.0",
            description="A test action movie",
            release_date=date.today()
        )
        
        # Test feature extraction
        features = extract_features_from_movie(test_movie)
        print(f"✓ Feature extraction successful: {features}")
        
        # Test ML prediction
        predictor = MoviePredictor()
        result = predictor.predict_movie_success(features)
        print(f"✓ ML prediction successful: {result}")
        
        # Clean up test movie
        test_movie.delete()
        
        print("✓ All system tests passed!")
        return True
        
    except Exception as e:
        print(f"✗ System test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("Movie Prediction System - Setup Script")
    print("=" * 40)
    
    # Setup Django
    setup_django()
    
    # Run migrations
    print("Applying database migrations...")
    try:
        execute_from_command_line(['manage.py', 'migrate'])
        print("✓ Database migrations applied")
    except Exception as e:
        print(f"✗ Migration failed: {e}")
        return
    
    # Run system checks
    run_system_checks()
    
    # Create test data
    create_test_user()
    create_test_movies()
    
    # Train ML model
    print("Training ML model...")
    try:
        from movies.ml_model.predictor import MoviePredictor
        predictor = MoviePredictor()
        accuracy = predictor.train_model()
        print(f"✓ ML model trained with {accuracy:.2f}% accuracy")
    except Exception as e:
        print(f"✗ ML model training failed: {e}")
        print("  (System will use fallback prediction method)")
    
    # Test system functionality
    test_system_functionality()
    
    print("\n" + "=" * 40)
    print("Setup Complete! 🎬")
    print("=" * 40)
    print("Quick Start Guide:")
    print("1. Run: python manage.py runserver 8001")
    print("2. Open: http://127.0.0.1:8001/")
    print("3. Login with: username='testuser', password='testpass123'")
    print("4. Go to: http://127.0.0.1:8001/predict/")
    print("5. Test movie prediction!")
    print("\nFor detailed instructions, see: MOVIE_PREDICTION_GUIDE.md")

if __name__ == '__main__':
    main()
