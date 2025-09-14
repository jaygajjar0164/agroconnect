from django.contrib import admin
from .models import User, CommunityQuestion, CommunityReply

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'location', 'phone_number', 'is_active', 'created_at']
    list_filter = ['is_active', 'is_staff', 'created_at']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'location']
    ordering = ['-created_at']

@admin.register(CommunityQuestion)
class CommunityQuestionAdmin(admin.ModelAdmin):
    list_display = ['question', 'user', 'is_featured', 'is_answered', 'likes', 'created_at']
    list_filter = ['is_featured', 'is_answered', 'created_at']
    search_fields = ['question', 'user__username']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(CommunityReply)
class CommunityReplyAdmin(admin.ModelAdmin):
    list_display = ['reply', 'question', 'user', 'is_helpful', 'likes', 'created_at']
    list_filter = ['is_helpful', 'created_at']
    search_fields = ['reply', 'user__username', 'question__question']
    ordering = ['-created_at']
    readonly_fields = ['created_at']
