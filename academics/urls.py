from django.urls import path
from . import views

app_name = 'academics'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('calculator/', views.calculator, name='calculator'),
    path('semester/add/', views.add_semester, name='add_semester'),
    path('semester/<int:pk>/', views.semester_detail, name='semester_detail'),
    path('semester/<int:pk>/delete/', views.delete_semester, name='delete_semester'),
    path('semester/<int:pk>/marksheet/', views.marksheet, name='marksheet'),
    path('semester/<int:pk>/marksheet/pdf/', views.marksheet_pdf, name='marksheet_pdf'),
    path('semester/<int:pk>/subject/add/', views.add_subject, name='add_subject'),
    path('subject/<int:pk>/edit/', views.edit_subject, name='edit_subject'),
    path('subject/<int:pk>/delete/', views.delete_subject, name='delete_subject'),

    path('planner/', views.planner, name='planner'),
    path('planner/<int:pk>/toggle/', views.toggle_task, name='toggle_task'),
    path('planner/<int:pk>/delete/', views.delete_task, name='delete_task'),

    path('attendance/', views.attendance, name='attendance'),
    path('attendance/<int:pk>/delete/', views.delete_attendance, name='delete_attendance'),

    path('goals/', views.goals, name='goals'),
    path('goals/<int:pk>/toggle/', views.toggle_goal, name='toggle_goal'),
    path('goals/<int:pk>/delete/', views.delete_goal, name='delete_goal'),
]
