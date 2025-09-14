from django.urls import path
from . import views

urlpatterns = [
    path('predict/', views.predict_crop, name='predict_crop'),
    path('options/', views.get_available_options, name='get_options'),
    path('history/', views.prediction_history, name='prediction_history'),
    path('train/', views.train_model, name='train_model'),
]
