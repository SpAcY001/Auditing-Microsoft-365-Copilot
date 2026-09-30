def split_budget(total_epsilon, n_queries, sensitivity, true_values, noises):
    # Split the total privacy budget equally across queries.
    epsilon_each = total_epsilon / n_queries

    # Calculate the shared Laplace noise scale.
    b = sensitivity / epsilon_each

    # Add the supplied pre-drawn noise directly to each true value.
    released_values = [
        true_values[i] + noises[i]
        for i in range(n_queries)
    ]

    return epsilon_each, b, released_values


total_epsilon = 1.2
n_queries = 3
sensitivity = 1
true_values = [85, 40, 12]
noises = [2.3, -1.1, 0.6]

epsilon_each, b, released_values = split_budget(
    total_epsilon, n_queries, sensitivity, true_values, noises
)

print(f"Epsilon per query: {epsilon_each:.2f}")
print(f"Laplace noise scale b: {b:.2f}")
print("Released values:", released_values)