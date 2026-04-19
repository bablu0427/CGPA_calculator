from django.contrib import admin
from .models import Semester, Subject, Goal, AttendanceRecord, PlannerTask

class SubjectInline(admin.TabularInline):
    model = Subject
    extra = 1

@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ('user', 'name', 'year', 'sgpa', 'total_credits')
    list_filter = ('name', 'year')
    inlines = [SubjectInline]

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'semester', 'credits', 'internal', 'external', 'grade')
    list_filter = ('grade',)

admin.site.register(Goal)
admin.site.register(AttendanceRecord)
admin.site.register(PlannerTask)
