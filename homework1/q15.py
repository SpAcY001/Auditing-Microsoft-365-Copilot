def pgd_attack(x0, grad_signs, eps, alpha, steps):
    x = x0
    trace = []

    # Keep the allowed interval centered on the original input.
    lower_bound = x0 - eps
    upper_bound = x0 + eps

    for step in range(steps):
        # Update using the gradient sign for this step.
        x = x + alpha * grad_signs[step]

        # Project into the allowed perturbation interval.
        x = max(lower_bound, min(x, upper_bound))

        # Clip to the valid input range [0, 1].
        x = max(0.0, min(x, 1.0))

        trace.append(x)

    return trace, x


def model_extraction_cost(d, queries_per_dim, cost_per_query):
    # Estimate queries and cost using the given per-dimension rate.
    total_queries = d * queries_per_dim
    total_cost = total_queries * cost_per_query

    return total_queries, total_cost


# Run PGD on the given input.
trace, final_value = pgd_attack(
    x0=0.40,
    grad_signs=[-1, -1, -1],
    eps=0.05,
    alpha=0.03,
    steps=3
)

print("PGD trace:")
for step, value in enumerate(trace, start=1):
    print(f"Step {step}: x_adv = {value:.2f}")

print(f"Final x_adv: {final_value:.2f}")

# Estimate model extraction queries and dollar cost.
total_queries, total_cost = model_extraction_cost(
    d=75,
    queries_per_dim=175,
    cost_per_query=0.0015
)

print(f"\nEstimated query count: {total_queries:,}")
print(f"Estimated total cost: ${total_cost:.2f}")