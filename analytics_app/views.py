from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from academics.utils import calc_cgpa


@login_required
def analytics_view(request):
    semesters = list(request.user.semesters.all())
    sgpa_labels = [s.name for s in semesters]
    sgpa_values = [s.sgpa for s in semesters]

    # CGPA trend (cumulative)
    cgpa_trend = []
    running = []
    for s in semesters:
        running.append(s)
        cgpa_trend.append(calc_cgpa(running))

    # Subject-wise performance (latest semester)
    subj_labels, subj_values = [], []
    if semesters:
        last = semesters[-1]
        for s in last.subjects.all():
            subj_labels.append(s.name[:18])
            subj_values.append(s.total)

    # Weak subjects (across all semesters): grade points <= 6
    weak = []
    for sem in semesters:
        for s in sem.subjects.all():
            if s.grade_points <= 6:
                weak.append({'name': s.name, 'sem': sem.name, 'grade': s.grade, 'total': s.total})

    # Grade distribution
    grade_count = {}
    for sem in semesters:
        for s in sem.subjects.all():
            grade_count[s.grade] = grade_count.get(s.grade, 0) + 1

    return render(request, 'analytics/analytics.html', {
        'sgpa_labels': sgpa_labels,
        'sgpa_values': sgpa_values,
        'cgpa_trend': cgpa_trend,
        'subj_labels': subj_labels,
        'subj_values': subj_values,
        'weak': weak,
        'grade_labels': list(grade_count.keys()),
        'grade_values': list(grade_count.values()),
        'cgpa': calc_cgpa(semesters),
    })


@login_required
def ai_view(request):
    """Heuristic AI: predict future CGPA + suggest grades to hit target."""
    semesters = list(request.user.semesters.all())
    cgpa = calc_cgpa(semesters)
    target = getattr(request.user.profile, 'target_cgpa', 8.5)

    # Trend prediction (simple linear)
    sgpas = [s.sgpa for s in semesters if s.sgpa > 0]
    predicted = None
    if len(sgpas) >= 2:
        delta = (sgpas[-1] - sgpas[0]) / max(len(sgpas) - 1, 1)
        predicted = round(min(10, max(0, sgpas[-1] + delta)), 2)

    # Required average SGPA for remaining semesters (assume 8 total)
    completed = len(semesters)
    remaining = max(0, 8 - completed)
    required_sgpa = None
    if remaining > 0 and completed > 0:
        # Total need: target * 8 = current_total + required * remaining
        current_total = cgpa * completed
        required_sgpa = round((target * 8 - current_total) / remaining, 2)

    suggestions = []
    if cgpa and cgpa < target:
        suggestions.append(f"Your CGPA ({cgpa}) is below your target ({target}). Focus on weak subjects.")
    if predicted and predicted < target:
        suggestions.append(f"Predicted next SGPA is {predicted}. Improve consistency to reach {target}.")
    weak = []
    for sem in semesters:
        for s in sem.subjects.all():
            if s.grade_points <= 5:
                weak.append(s.name)
    if weak:
        suggestions.append(f"Improve focus on: {', '.join(weak[:5])}.")
    if not suggestions:
        suggestions.append("Great work — you're on track. Keep maintaining your current pace! 🚀")

    return render(request, 'analytics/ai.html', {
        'cgpa': cgpa,
        'target': target,
        'predicted': predicted,
        'required_sgpa': required_sgpa,
        'completed': completed,
        'remaining': remaining,
        'suggestions': suggestions,
    })
