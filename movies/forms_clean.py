from django import forms
from .models import Movie

class MovieForm(forms.ModelForm):
    """Enhanced movie prediction form with comprehensive validation and styling"""
    
    GENRE_CHOICES = [
        ('action', 'Action'),
        ('adventure', 'Adventure'),
        ('animation', 'Animation'),
        ('comedy', 'Comedy'),
        ('crime', 'Crime'),
        ('documentary', 'Documentary'),
        ('drama', 'Drama'),
        ('family', 'Family'),
        ('fantasy', 'Fantasy'),
        ('history', 'History'),
        ('horror', 'Horror'),
        ('music', 'Music'),
        ('mystery', 'Mystery'),
        ('romance', 'Romance'),
        ('science_fiction', 'Science Fiction'),
        ('thriller', 'Thriller'),
        ('war', 'War'),
        ('western', 'Western'),
    ]
    
    genre = forms.ChoiceField(
        choices=GENRE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control form-select',
            'required': True
        }),
        help_text="Select the primary genre of your movie"
    )
    
    class Meta:
        model = Movie
        fields = ['name', 'genre', 'budget', 'description']
        labels = {
            'name': 'Movie Title',
            'genre': 'Genre',
            'budget': 'Budget (in millions USD)',
            'description': 'Movie Description'
        }
        help_texts = {
            'name': 'Enter the title of your movie (2-100 characters)',
            'budget': 'Enter budget in millions (e.g., 50 for $50 million)',
            'description': 'Provide a brief description or plot summary (optional)'
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., The Great Adventure',
                'maxlength': 100,
                'required': True
            }),
            'budget': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 100',
                'pattern': '[0-9]+(\\.[0-9]+)?',
                'title': 'Enter a number (e.g., 50 for $50 million)'
            }),
            'description': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'Brief description of the movie plot...'
            })
        }
    
    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name:
            if len(name.strip()) < 2:
                raise forms.ValidationError('Movie title must be at least 2 characters long.')
            if len(name.strip()) > 100:
                raise forms.ValidationError('Movie title cannot exceed 100 characters.')
            return name.strip()
        return name
    
    def clean_budget(self):
        budget = self.cleaned_data.get('budget')
        if budget:
            try:
                budget_float = float(budget)
                if budget_float < 0.1:
                    raise forms.ValidationError("Budget must be at least $0.1 million")
                if budget_float > 1000:
                    raise forms.ValidationError("Budget cannot exceed $1000 million")
                return str(budget_float)
            except ValueError:
                raise forms.ValidationError("Please enter a valid number (e.g., 50 for $50 million)")
        return budget
