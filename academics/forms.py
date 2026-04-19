from django import forms
from .models import Semester, Subject, Goal, AttendanceRecord, PlannerTask

class SemesterForm(forms.ModelForm):
    class Meta:
        model = Semester
        fields = ('name', 'year')

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ('code', 'name', 'credits', 'internal', 'external')

class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ('title', 'target_cgpa', 'deadline')
        widgets = {'deadline': forms.DateInput(attrs={'type': 'date'})}

class AttendanceForm(forms.ModelForm):
    class Meta:
        model = AttendanceRecord
        fields = ('subject_name', 'classes_held', 'classes_attended')

class PlannerForm(forms.ModelForm):
    class Meta:
        model = PlannerTask
        fields = ('title', 'notes', 'due_date', 'priority')
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
