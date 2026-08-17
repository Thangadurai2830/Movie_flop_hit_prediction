from django.core.management.base import BaseCommand
from movies.models import Movie, Prediction
from movies.ml_model.predictor import MoviePredictor, extract_features_from_movie
from django.contrib.auth import get_user_model
from datetime import date

User = get_user_model()

class Command(BaseCommand):
    help = 'Create sample movie data for demonstration'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating sample movie data...'))
        
        # Get or create admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@example.com', 'is_staff': True, 'is_superuser': True}
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
        
        # Sample movies data
        sample_movies = [
            {
                'name': 'Avatar: The Way of Water',
                'release_date': date(2022, 12, 16),
                'genre': 'Sci-Fi',
                'director': 'James Cameron',
                'cast': 'Sam Worthington, Zoe Saldana, Sigourney Weaver',
                'budget': '350 million',
                'description': 'Jake Sully lives with his newfound family formed on the extrasolar moon Pandora.'
            },
            {
                'name': 'Black Panther: Wakanda Forever',
                'release_date': date(2022, 11, 11),
                'genre': 'Action',
                'director': 'Ryan Coogler',
                'cast': 'Letitia Wright, Lupita Nyongo, Danai Gurira',
                'budget': '250 million',
                'description': 'The people of Wakanda fight to protect their home from intervening world powers.'
            },
            {
                'name': 'The Batman',
                'release_date': date(2022, 3, 4),
                'genre': 'Action',
                'director': 'Matt Reeves',
                'cast': 'Robert Pattinson, Zoe Kravitz, Jeffrey Wright',
                'budget': '185 million',
                'description': 'Batman ventures into Gothams underworld when a sadistic killer leaves behind a trail of cryptic clues.'
            },
            {
                'name': 'Top Gun: Maverick',
                'release_date': date(2022, 5, 27),
                'genre': 'Action',
                'director': 'Joseph Kosinski',
                'cast': 'Tom Cruise, Miles Teller, Jennifer Connelly',
                'budget': '170 million',
                'description': 'After thirty years, Maverick is still pushing the envelope as a top naval aviator.'
            },
            {
                'name': 'Scream',
                'release_date': date(2022, 1, 14),
                'genre': 'Horror',
                'director': 'Matt Bettinelli-Olpin',
                'cast': 'Melissa Barrera, Jenna Ortega, Jack Quaid',
                'budget': '24 million',
                'description': 'Twenty-five years after the original series of murders in Woodsboro, a new Ghostface emerges.'
            }
        ]
        
        predictor = MoviePredictor()
        
        for movie_data in sample_movies:
            # Create movie if it doesn't exist
            movie, created = Movie.objects.get_or_create(
                name=movie_data['name'],
                defaults=movie_data
            )
            
            if created:
                self.stdout.write(f'Created movie: {movie.name}')
                
                # Create prediction
                try:
                    movie_features = extract_features_from_movie(movie)
                    prediction_result = predictor.predict_movie_success(movie_features)
                    
                    Prediction.objects.create(
                        movie=movie,
                        user=admin_user,
                        status=prediction_result['status'],
                        probability=prediction_result['probability'],
                    )
                    self.stdout.write(f'  Prediction: {prediction_result["status"]} ({prediction_result["probability"]:.1f}%)')
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'  Failed to create prediction: {str(e)}'))
            else:
                self.stdout.write(f'Movie already exists: {movie.name}')
        
        self.stdout.write(self.style.SUCCESS('Sample data creation completed!'))
