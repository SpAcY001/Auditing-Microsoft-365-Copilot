def portfolio_risk(threats):
    # Assign a band using the given risk thresholds.
    def risk_band(score):
        if score <= 6:
            return "Low"
        elif score <= 12:
            return "Medium"
        else:
            return "High"

    breakdown = []
    weighted_index = 0.0

    for name, likelihood, impact, weight in threats:
        # Calculate each threat's score and band.
        score = likelihood * impact
        breakdown.append((name, score, risk_band(score)))

        # Add this threat's weighted contribution to the overall index.
        weighted_index += score * weight

    # Sort threats from highest to lowest score.
    breakdown.sort(key=lambda threat: threat[1], reverse=True)

    return breakdown, weighted_index, risk_band(weighted_index)


threats = [
    ("Support bot", 4, 4, 0.40),
    ("Fraud model", 2, 5, 0.35),
    ("Recommender", 3, 2, 0.15),
    ("Internal tool", 1, 3, 0.10)
]

breakdown, weighted_index, overall_band = portfolio_risk(threats)

print("Sorted risk breakdown:")
for name, score, band in breakdown:
    print(f"{name}: score = {score}, band = {band}")

print(f"\nWeighted risk index: {weighted_index:.2f}")
print(f"Overall band: {overall_band}")