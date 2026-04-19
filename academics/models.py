from django.db import models
from django.contrib.auth.models import User


def marks_to_grade(total):
    """Convert total marks (out of 100) to letter grade and grade points (10-point scale)."""
    if total >= 90: return ('O', 10)
    if total >= 80: return ('A+', 9)
    if total >= 70: return ('A', 8)
    if total >= 60: return ('B+', 7)
    if total >= 55: return ('B', 6)
    if total >= 50: return ('C', 5)
    if total >= 40: return ('P', 4)
    return ('F', 0)


SEMESTER_CHOICES = [
    ('1-1', '1-1'), ('1-2', '1-2'),
    ('2-1', '2-1'), ('2-2', '2-2'),
    ('3-1', '3-1'), ('3-2', '3-2'),
    ('4-1', '4-1'), ('4-2', '4-2'),
]


class Semester(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='semesters')
    name = models.CharField(max_length=10, choices=SEMESTER_CHOICES)
    year = models.PositiveIntegerField(default=2024)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        unique_together = ('user', 'name')

    def __str__(self):
        return f"{self.user.username} - Sem {self.name}"

    @property
    def total_credits(self):
        return sum(s.credits for s in self.subjects.all())

    @property
    def sgpa(self):
        subs = self.subjects.all()
        total_credits = sum(s.credits for s in subs)
        if total_credits == 0:
            return 0.0
        weighted = sum(s.credits * s.grade_points for s in subs)
        return round(weighted / total_credits, 2)

    @property
    def total_marks(self):
        return sum(s.total for s in self.subjects.all())

    @property
    def percentage(self):
        subs = self.subjects.all()
        if not subs:
            return 0
        return round(sum(s.total for s in subs) / len(subs), 2)

    @property
    def has_backlog(self):
        return self.subjects.filter(grade='F').exists()

    @property
    def backlog_count(self):
        return self.subjects.filter(grade='F').count()


class Subject(models.Model):
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='subjects')
    code = models.CharField(max_length=20, blank=True)
    name = models.CharField(max_length=120)
    credits = models.PositiveIntegerField(default=3)
    internal = models.PositiveIntegerField(default=0, help_text="Out of 30")
    external = models.PositiveIntegerField(default=0, help_text="Out of 70")
    grade = models.CharField(max_length=3, blank=True)
    grade_points = models.FloatField(default=0)

    class Meta:
        ordering = ['id']

    def save(self, *args, **kwargs):
        self.total = (self.internal or 0) + (self.external or 0)
        g, gp = marks_to_grade(self.total)
        self.grade = g
        self.grade_points = gp
        super().save(*args, **kwargs)

    @property
    def total(self):
        return (self.internal or 0) + (self.external or 0)

    @total.setter
    def total(self, value):
        pass  # allow assignment in save() without storing

    @property
    def status(self):
        return 'PASS' if self.grade != 'F' else 'FAIL'

    def __str__(self):
        return f"{self.name} ({self.semester.name})"


class Goal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='goals')
    title = models.CharField(max_length=120)
    target_cgpa = models.FloatField()
    deadline = models.DateField(null=True, blank=True)
    achieved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class AttendanceRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendance')
    subject_name = models.CharField(max_length=120)
    classes_held = models.PositiveIntegerField(default=0)
    classes_attended = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def percentage(self):
        if self.classes_held == 0:
            return 0
        return round(self.classes_attended * 100 / self.classes_held, 2)

    def __str__(self):
        return f"{self.subject_name} ({self.percentage}%)"


class PlannerTask(models.Model):
    PRIORITY = [('low', 'Low'), ('med', 'Medium'), ('high', 'High')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=140)
    notes = models.TextField(blank=True)
    due_date = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=4, choices=PRIORITY, default='med')
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['completed', 'due_date', '-created_at']
