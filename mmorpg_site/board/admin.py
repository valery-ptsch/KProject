from django.contrib import admin
from .models import Category, Post, Reply, OneTimeCode, Newsletter

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Reply)
class ReplyAdmin(admin.ModelAdmin):
    list_display = ['post', 'author', 'created_at', 'accepted']
    list_filter = ['accepted', 'created_at']
    search_fields = ['text', 'post__title']

@admin.register(OneTimeCode)
class OneTimeCodeAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'created_at']
    list_filter = ['created_at']

@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'sent_at']
    list_filter = ['sent_at']