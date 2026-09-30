def triage_severity(users, sensitivity, active):
    # Calculate the base score, capped at 5.
    base = min(5, 1 + users // 1000)

    # Double the score if the incident is active.
    score = base * sensitivity * (2 if active else 1)

    # Assign severity using the given thresholds.
    if score >= 30:
        severity = "P1-Critical"
    elif score >= 15:
        severity = "P2"
    else:
        severity = "P3"

    return score, severity


def batch_triage(incidents):
    results = []
    p1_count = 0

    for name, users, sensitivity, active in incidents:
        # Apply triage to each incident.
        score, severity = triage_severity(users, sensitivity, active)
        results.append((name, score, severity))

        # Count critical incidents.
        if severity == "P1-Critical":
            p1_count += 1

    # Sort incidents from highest to lowest score.
    results.sort(key=lambda incident: incident[1], reverse=True)

    return results, p1_count


incidents = [
    ("Incident A", 4200, 4, True),
    ("Incident B", 800, 5, False),
    ("Incident C", 15000, 3, True)
]

results, p1_count = batch_triage(incidents)

print("Sorted triage results:")
for name, score, severity in results:
    print(f"{name}: score = {score}, severity = {severity}")

print(f"\nP1-Critical count: {p1_count}")