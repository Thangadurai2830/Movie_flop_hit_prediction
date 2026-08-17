from django.core.management.base import BaseCommand
from movies.ml_model.predictor import MoviePredictor

class Command(BaseCommand):
    help = 'Train the movie prediction machine learning model'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting model training...'))
        
        predictor = MoviePredictor()
        accuracy = predictor.train_model()
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Model training completed successfully! Accuracy: {accuracy:.2f}'
            )
        )
