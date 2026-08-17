from django import forms
from django.core.validators import MinValueValidator
from .models import Movie

class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ['name', 'release_date', 'genre', 'director', 'cast', 'budget', 'description', 'poster']
        labels = {
            'name': 'Movie Title',
            'release_date': 'Release Date',
            'genre': 'Genre',
            'director': 'Director',
            'cast': 'Main Cast',
            'budget': 'Budget (in millions USD)',
            'description': 'Plot Summary',
            'poster': 'Movie Poster (Optional)'
        }
        help_texts = {
            'name': 'Enter the full title of the movie',
            'genre': 'Select the primary genre',
            'director': 'Name of the director',
            'cast': 'Main actors (comma separated)',
            'budget': 'Enter budget amount (e.g., 50 for $50 million)',
            'description': 'Brief plot summary or description',
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Avengers: Endgame',
                'required': True
            }),
            'release_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'required': True
            }),
            'genre': forms.Select(choices=[
                ('Action', 'Action'),
                ('Comedy', 'Comedy'),
                ('Drama', 'Drama'),
                ('Horror', 'Horror'),
                ('Romance', 'Romance'),
                ('Sci-Fi', 'Sci-Fi'),
                ('Thriller', 'Thriller'),
                ('Adventure', 'Adventure'),
            ], attrs={
                'class': 'form-control',
                'required': True
            }),
            'director': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Christopher Nolan'
            }),
            'cast': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Robert Downey Jr., Chris Evans'
            }),
            'budget': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 50',
                'type': 'number',
                'min': '1',
                'max': '500'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Brief plot summary...'
            }),
            'poster': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            })
        }
    
    def clean_budget(self):
        budget = self.cleaned_data.get('budget')
        if budget:
            try:
                budget_float = float(budget)
                if budget_float < 1:
                    raise forms.ValidationError("Budget must be at least $1 million")
                if budget_float > 500:
                    raise forms.ValidationError("Budget cannot exceed $500 million")
                return str(budget_float) + " million"
            except ValueError:
                raise forms.ValidationError("Please enter a valid number")
        return budget
