from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.contrib import messages
from .models import Movie, Prediction

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('name', 'release_date', 'genre', 'director', 'budget', 'prediction_status')
    search_fields = ('name', 'director', 'genre')
    list_filter = ('genre', 'release_date')
    readonly_fields = ('prediction_info',)
    
    def prediction_status(self, obj):
        try:
            prediction = obj.prediction
            color = 'green' if prediction.status == 'Success' else 'red'
            # First format the number, then apply HTML
            formatted_prob = "{:.1f}%".format(float(prediction.probability))
            return format_html(
                '<span style="color: {};">{} ({})</span>',
                color,
                prediction.status,
                formatted_prob
            )
        except:
            return format_html('<span style="color: gray;">No prediction</span>')
    prediction_status.short_description = 'ML Prediction'
    
    def prediction_info(self, obj):
        try:
            prediction = obj.prediction
            # Format numbers before passing to format_html
            formatted_prob = "{:.2f}%".format(float(prediction.probability))
            return format_html(
                '<div><strong>Status:</strong> {}<br>'
                '<strong>Probability:</strong> {}<br>'
                '<strong>Date:</strong> {}<br>'
                '<strong>User:</strong> {}</div>',
                prediction.status,
                formatted_prob,
                prediction.date_predicted,
                prediction.user.username
            )
        except:
            return 'No prediction available'
    prediction_info.short_description = 'Prediction Details'

@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ('movie', 'user', 'status', 'get_formatted_probability', 'date_predicted', 'confidence_level')
    list_filter = ('status', 'date_predicted')
    search_fields = ('movie__name', 'user__username')
    readonly_fields = ('confidence_level', 'prediction_details')
    
    def get_formatted_probability(self, obj):
        # Format as float first, then return as string
        return "{:.1f}%".format(float(obj.probability))
    get_formatted_probability.short_description = 'Probability'
    
    def confidence_level(self, obj):
        prob = float(obj.probability)
        confidence = max(prob, 100 - prob)
        if confidence >= 80:
            color = 'green'
            level = 'High'
        elif confidence >= 60:
            color = 'orange'
            level = 'Medium'
        else:
            color = 'red'
            level = 'Low'
        
        # Format number before HTML
        formatted_conf = "{:.1f}%".format(confidence)
        return format_html(
            '<span style="color: {};">{} ({})</span>',
            color,
            level,
            formatted_conf
        )
    confidence_level.short_description = 'Confidence'
    
    def prediction_details(self, obj):
        return format_html(
            '<div><strong>Movie:</strong> {}<br>'
            '<strong>Release Date:</strong> {}<br>'
            '<strong>Genre:</strong> {}<br>'
            '<strong>Budget:</strong> {}</div>',
            obj.movie.name,
            obj.movie.release_date,
            obj.movie.genre or 'N/A',
            obj.movie.budget or 'N/A'
        )
    prediction_details.short_description = 'Movie Details'