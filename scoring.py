def legal_form_points(name):
    text = name.lower().replace(".", "").replace(",", " ")
    words = text.split()
    last = words[-1] if words else ""
    is_gmbh = "gmbh" in text or "mbh" in words

    if "haftungsbeschr" in text or last == "ug":
        return 5
    if is_gmbh and "co" in words and last == "kg":
        return 45
    if last in ("ag", "se", "kgaa"):
        return 50
    if is_gmbh:
        return 40
    if last in ("kg", "ohg"):
        return 25
    return 0


def age_points(creation_date, today):
    if not creation_date:
        return 0
    age = today.year - int(creation_date[:4])
    if age >= 25:
        return 30
    if age >= 15:
        return 20
    if age >= 5:
        return 10
    return 0


def group_points(name):
    text = name.lower()
    for word in ("holding", "gruppe", "group", "beteiligung"):
        if word in text:
            return 20
    return 0


def score(name, creation_date, today):
    return legal_form_points(name) + age_points(creation_date, today) + group_points(name)