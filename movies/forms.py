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
        fields = ['name', 'poster', 'genre', 'director', 'budget', 'description']
        labels = {
            'name': 'Movie Title',
            'poster': 'Movie Poster',
            'genre': 'Genre',
            'director': 'Director',
            'budget': 'Budget (in millions USD)',
            'description': 'Movie Description'
        }
        help_texts = {
            'name': 'Enter the title of your movie (2-100 characters)',
            'poster': 'Upload a poster image for your movie (optional)',
            'director': 'Enter the name of the movie director',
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
            'poster': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'director': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Christopher Nolan',
                'maxlength': 100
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
    
    def clean_director(self):
        director = self.cleaned_data.get('director')
        if director:
            if len(director.strip()) < 2:
                raise forms.ValidationError('Director name must be at least 2 characters long.')
            if len(director.strip()) > 100:
                raise forms.ValidationError('Director name cannot exceed 100 characters.')
            return director.strip()
        return director
    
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

    def clean_poster(self):
        poster = self.cleaned_data.get('poster')
        if poster:
            # Check file size (limit to 5MB)
            if poster.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Image file size cannot exceed 5MB")
            
            # Check file extension
            valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
            if not any(poster.name.lower().endswith(ext) for ext in valid_extensions):
                raise forms.ValidationError("Please upload a valid image file (JPG, PNG, GIF, or WEBP)")
        
        return poster
