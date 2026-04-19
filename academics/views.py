from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from io import BytesIO

from .models import Semester, Subject, Goal, AttendanceRecord, PlannerTask
from .forms import SemesterForm, SubjectForm, GoalForm, AttendanceForm, PlannerForm
from .utils import calc_cgpa


@login_required
def dashboard(request):
    semesters = request.user.semesters.all()
    cgpa = calc_cgpa(semesters)
    total_credits = sum(s.total_credits for s in semesters)
    total_subjects = sum(s.subjects.count() for s in semesters)
    backlogs = sum(s.backlog_count for s in semesters)
    sgpa_data = [{'name': s.name, 'sgpa': s.sgpa} for s in semesters]
    return render(request, 'academics/dashboard.html', {
        'semesters': semesters,
        'cgpa': cgpa,
        'total_credits': total_credits,
        'total_subjects': total_subjects,
        'backlogs': backlogs,
        'sgpa_data': sgpa_data,
        'target_cgpa': getattr(request.user.profile, 'target_cgpa', 8.5),
    })


@login_required
def calculator(request):
    semesters = request.user.semesters.all()
    cgpa = calc_cgpa(semesters)
    return render(request, 'academics/calculator.html', {
        'semesters': semesters, 'cgpa': cgpa,
    })


@login_required
def add_semester(request):
    if request.method == 'POST':
        form = SemesterForm(request.POST)
        if form.is_valid():
            sem = form.save(commit=False)
            sem.user = request.user
            try:
                sem.save()
                messages.success(request, f"Semester {sem.name} added.")
                return redirect('academics:semester_detail', pk=sem.pk)
            except Exception:
                messages.error(request, "Semester already exists.")
    else:
        form = SemesterForm()
    return render(request, 'academics/add_semester.html', {'form': form})


@login_required
def semester_detail(request, pk):
    sem = get_object_or_404(Semester, pk=pk, user=request.user)
    return render(request, 'academics/semester_detail.html', {'sem': sem})


@login_required
def delete_semester(request, pk):
    sem = get_object_or_404(Semester, pk=pk, user=request.user)
    sem.delete()
    messages.success(request, "Semester deleted.")
    return redirect('academics:dashboard')


@login_required
def add_subject(request, pk):
    sem = get_object_or_404(Semester, pk=pk, user=request.user)
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            sub = form.save(commit=False)
            sub.semester = sem
            sub.save()
            messages.success(request, "Subject added.")
            return redirect('academics:semester_detail', pk=sem.pk)
    else:
        form = SubjectForm()
    return render(request, 'academics/subject_form.html', {'form': form, 'sem': sem})


@login_required
def edit_subject(request, pk):
    sub = get_object_or_404(Subject, pk=pk, semester__user=request.user)
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=sub)
        if form.is_valid():
            form.save()
            return redirect('academics:semester_detail', pk=sub.semester.pk)
    else:
        form = SubjectForm(instance=sub)
    return render(request, 'academics/subject_form.html', {'form': form, 'sem': sub.semester, 'edit': True})


@login_required
def delete_subject(request, pk):
    sub = get_object_or_404(Subject, pk=pk, semester__user=request.user)
    sem_id = sub.semester.pk
    sub.delete()
    return redirect('academics:semester_detail', pk=sem_id)


@login_required
def marksheet(request, pk):
    sem = get_object_or_404(Semester, pk=pk, user=request.user)
    return render(request, 'academics/marksheet.html', {'sem': sem})


@login_required
def marksheet_pdf(request, pk):
    sem = get_object_or_404(Semester, pk=pk, user=request.user)
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title=f"Marksheet-{sem.name}")
    styles = getSampleStyleSheet()
    flow = []
    flow.append(Paragraph(f"<b>Academic Marksheet</b>", styles['Title']))
    flow.append(Paragraph(f"Student: {request.user.get_full_name() or request.user.username}", styles['Normal']))
    flow.append(Paragraph(f"Semester: {sem.name} &nbsp;&nbsp; Year: {sem.year}", styles['Normal']))
    flow.append(Spacer(1, 12))

    data = [['Code', 'Subject', 'Credits', 'Internal', 'External', 'Total', 'Grade', 'GP']]
    for s in sem.subjects.all():
        data.append([s.code or '-', s.name, s.credits, s.internal, s.external, s.total, s.grade, s.grade_points])

    t = Table(data, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f2937')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.HexColor('#f3f4f6')]),
    ]))
    flow.append(t)
    flow.append(Spacer(1, 16))
    flow.append(Paragraph(f"<b>SGPA:</b> {sem.sgpa} &nbsp;&nbsp; <b>Total Credits:</b> {sem.total_credits}", styles['Heading3']))
    flow.append(Paragraph(f"<b>Total Marks:</b> {sem.total_marks} &nbsp;&nbsp; <b>Result:</b> {'FAIL (Backlog)' if sem.has_backlog else 'PASS'}", styles['Normal']))

    doc.build(flow)
    pdf = buf.getvalue()
    buf.close()
    resp = HttpResponse(pdf, content_type='application/pdf')
    resp['Content-Disposition'] = f'attachment; filename="marksheet_{sem.name}.pdf"'
    return resp


# ---------- Planner ----------
@login_required
def planner(request):
    if request.method == 'POST':
        form = PlannerForm(request.POST)
        if form.is_valid():
            t = form.save(commit=False)
            t.user = request.user
            t.save()
            return redirect('academics:planner')
    else:
        form = PlannerForm()
    tasks = request.user.tasks.all()
    return render(request, 'academics/planner.html', {'form': form, 'tasks': tasks})


@login_required
def toggle_task(request, pk):
    t = get_object_or_404(PlannerTask, pk=pk, user=request.user)
    t.completed = not t.completed
    t.save()
    return redirect('academics:planner')


@login_required
def delete_task(request, pk):
    t = get_object_or_404(PlannerTask, pk=pk, user=request.user)
    t.delete()
    return redirect('academics:planner')


# ---------- Attendance ----------
@login_required
def attendance(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            a = form.save(commit=False)
            a.user = request.user
            a.save()
            return redirect('academics:attendance')
    else:
        form = AttendanceForm()
    records = request.user.attendance.all()
    overall = 0
    if records:
        held = sum(r.classes_held for r in records)
        att = sum(r.classes_attended for r in records)
        overall = round(att * 100 / held, 2) if held else 0
    return render(request, 'academics/attendance.html', {'form': form, 'records': records, 'overall': overall})


@login_required
def delete_attendance(request, pk):
    a = get_object_or_404(AttendanceRecord, pk=pk, user=request.user)
    a.delete()
    return redirect('academics:attendance')


# ---------- Goals ----------
@login_required
def goals(request):
    if request.method == 'POST':
        form = GoalForm(request.POST)
        if form.is_valid():
            g = form.save(commit=False)
            g.user = request.user
            g.save()
            return redirect('academics:goals')
    else:
        form = GoalForm()
    goals_list = request.user.goals.all().order_by('-created_at')
    return render(request, 'academics/goals.html', {'form': form, 'goals': goals_list})


@login_required
def toggle_goal(request, pk):
    g = get_object_or_404(Goal, pk=pk, user=request.user)
    g.achieved = not g.achieved
    g.save()
    return redirect('academics:goals')


@login_required
def delete_goal(request, pk):
    g = get_object_or_404(Goal, pk=pk, user=request.user)
    g.delete()
    return redirect('academics:goals')
