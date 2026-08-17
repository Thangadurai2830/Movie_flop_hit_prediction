from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('list/', views.movie_list, name='movie_list'),
    path('movie/<int:pk>/', views.movie_detail, name='movie_detail'),
    path('predict/', views.movie_form, name='movie_form'),
    path('result/<int:pk>/', views.result, name='result'),
    path('admin/train-model/', views.train_model_view, name='train_model'),
    
    # API endpoints
    path('api/predict/', views.api_predict_movie, name='api_predict_movie'),
    path('api/stats/', views.api_movie_stats, name='api_movie_stats'),
    path('api/health/', views.system_health_check, name='system_health_check'),
]