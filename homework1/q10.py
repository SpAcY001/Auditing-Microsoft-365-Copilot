from collections import Counter


def k_anonymity(records, quasi_identifiers, k_threshold):
    # Count records with each combination of quasi-identifier values.
    group_counts = Counter(
        tuple(record[field] for field in quasi_identifiers)
        for record in records
    )

    # Achieved k is the smallest group size (0 if there are no records).
    achieved_k = min(group_counts.values(), default=0)

    # Find combinations with fewer records than the required threshold.
    violations = [
        (combination, count)
        for combination, count in group_counts.items()
        if count < k_threshold
    ]

    return achieved_k, violations


# Each tuple specifies an age range, ZIP code, sex, and record count.
groups = [
    ("20-29", "941**", "F", 5),
    ("20-29", "941**", "M", 4),
    ("30-39", "941**", "F", 2),
    ("30-39", "941**", "M", 1),
    ("40-49", "950**", "F", 3)
]

# Expand the groups into 15 individual record dictionaries.
records = []
for age_range, zip_code, sex, count in groups:
    for _ in range(count):
        records.append({
            "age_range": age_range,
            "zip_code": zip_code,
            "sex": sex
        })

quasi_identifiers = ["age_range", "zip_code", "sex"]
k_threshold = 3

achieved_k, violations = k_anonymity(
    records, quasi_identifiers, k_threshold
)

print(f"Total records: {len(records)}")
print(f"Achieved k: {achieved_k}")
print(f"Violating combinations (group size < {k_threshold}):")
for combination, size in violations:
    print(f"{combination}: size = {size}")