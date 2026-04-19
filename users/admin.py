from django.contrib import admin
from .models import Profile, Notification

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'roll_number', 'branch', 'college', 'target_cgpa')
    search_fields = ('user__username', 'roll_number', 'college')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'is_read', 'created_at')
    list_filter = ('is_read',)
