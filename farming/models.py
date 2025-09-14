from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class User(AbstractUser):
    """Custom User model extending Django's AbstractUser"""
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.username

class CommunityQuestion(models.Model):
    """Community forum questions and answers"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='questions')
    question = models.TextField()
    answer = models.TextField(blank=True, null=True)
    likes = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    is_answered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Community Question"
        verbose_name_plural = "Community Questions"
    
    def __str__(self):
        return f"{self.question[:50]}... by {self.user.username}"

class CommunityReply(models.Model):
    """Replies to community questions"""
    question = models.ForeignKey(CommunityQuestion, on_delete=models.CASCADE, related_name='replies')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='replies')
    reply = models.TextField()
    likes = models.PositiveIntegerField(default=0)
    is_helpful = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Community Reply"
        verbose_name_plural = "Community Replies"
    
    def __str__(self):
        return f"Reply by {self.user.username} to {self.question.question[:30]}..."