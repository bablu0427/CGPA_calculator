def calc_cgpa(semesters):
    total_c = 0
    total_w = 0
    for s in semesters:
        c = s.total_credits
        if c == 0:
            continue
        total_c += c
        total_w += s.sgpa * c
    if total_c == 0:
        return 0.0
    return round(total_w / total_c, 2)
