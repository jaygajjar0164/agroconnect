from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('weather/', views.weather, name='weather'),
    path('api/weather/', views.get_weather_data, name='get_weather_data'),
    path('chatbot/', views.chatbot, name='chatbot'),
    path('disease-detection/', views.disease_detection, name='disease_detection'),
    path('market/', views.market, name='market'),
    path('community/', views.community, name='community'),
    path('community/delete-question/<int:question_id>/', views.delete_question, name='delete_question'),
    path('community/delete-reply/<int:reply_id>/', views.delete_reply, name='delete_reply'),
    # Authentication URLs
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    # About page
    path('about/', views.about_view, name='about'),
]