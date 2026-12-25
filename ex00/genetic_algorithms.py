import random
import subprocess
import re
import sys
from pathlib import Path


# Locations measured by the cellular program
LOCATIONS = ["dorms", "kitchen", "showers", "cluster", "entrance"]

MIN_FREQUENCY = 45.0
MAX_FREQUENCY = 50.0
NUMBER_OF_FREQUENCIES = 4


# Find the cellular program
def find_cellular_program():
    folder = Path(__file__).resolve().parent
    program = folder / "cellular_linux"

    if not program.exists():
        raise FileNotFoundError("cellular_linux was not found.")

    return str(program)


# Create one individual with four random frequencies
def create_individual():
    individual = []

    for i in range(NUMBER_OF_FREQUENCIES):
        frequency = round(
            random.uniform(MIN_FREQUENCY, MAX_FREQUENCY), 2
        )
        individual.append(frequency)

    return individual


# Create the initial population
def create_population(population_size):
    population = []

    for i in range(population_size):
        individual = create_individual()
        population.append(individual)

    return population


# Evaluate one individual using the cellular program
def evaluate_individual(individual, cellular_program):
    command = [cellular_program]

    for frequency in individual:
        command.append(str(frequency))

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    output = result.stdout
    reliability = {}

    for location in LOCATIONS:
        pattern = location + r"\s*:\s*([0-9]+(?:\.[0-9]+)?)"
        match = re.search(pattern, output, re.IGNORECASE)

        if match is None:
            raise ValueError(
                "Could not find the reliability value for " + location
            )

        reliability[location] = float(match.group(1))

    # Calculate the fitness score
    average_quality = sum(reliability.values()) / len(LOCATIONS)
    weakest_quality = min(reliability.values())

    fitness = (0.70 * average_quality) + (0.30 * weakest_quality)

    return {
        "frequencies": individual,
        "reliability": reliability,
        "fitness": fitness
    }


# Evaluate all individuals in the population
def evaluate_population(population, cellular_program):
    evaluated_population = []

    for individual in population:
        result = evaluate_individual(individual, cellular_program)
        evaluated_population.append(result)

    return evaluated_population


# Select two parents from the best individuals
def select_parents(evaluated_population):
    sorted_population = sorted(
        evaluated_population,
        key=lambda item: item["fitness"],
        reverse=True
    )

    number_to_keep = max(2, len(sorted_population) // 5)
    parent_pool = sorted_population[:number_to_keep]

    parent1 = random.choice(parent_pool)["frequencies"]
    parent2 = random.choice(parent_pool)["frequencies"]

    return parent1, parent2


# Combine two parents to create a child
def crossover(parent1, parent2, crossover_rate):
    if random.random() > crossover_rate:
        return parent1.copy()

    crossover_point = random.randint(1, NUMBER_OF_FREQUENCIES - 1)

    child = (
        parent1[:crossover_point]
        + parent2[crossover_point:]
    )

    return child


# Randomly change some frequencies
def mutate(individual, mutation_rate):
    child = individual.copy()

    for i in range(NUMBER_OF_FREQUENCIES):
        if random.random() < mutation_rate:
            child[i] = round(
                random.uniform(MIN_FREQUENCY, MAX_FREQUENCY), 2
            )

    return child


# Create the next generation
def create_next_generation(
    evaluated_population,
    population_size,
    crossover_rate,
    mutation_rate
):
    sorted_population = sorted(
        evaluated_population,
        key=lambda item: item["fitness"],
        reverse=True
    )

    new_population = []

    # Keep the best individual
    best_individual = sorted_population[0]["frequencies"].copy()
    new_population.append(best_individual)

    while len(new_population) < population_size:

        parent1, parent2 = select_parents(evaluated_population)

        child = crossover(parent1, parent2, crossover_rate)

        child = mutate(child, mutation_rate)

        new_population.append(child)

    return new_population


# Display the best individual
def display_result(generation, best_result):
    print("\nGeneration:", generation)
    print("-" * 40)

    print("Best frequencies:", best_result["frequencies"])
    print("Fitness:", round(best_result["fitness"], 3))

    for location in LOCATIONS:
        value = best_result["reliability"][location]
        print(location, ":", round(value, 3))


# Read a positive integer from the user
def get_integer(prompt, default_value, minimum):
    while True:
        value = input(prompt + " [" + str(default_value) + "]: ").strip()

        if value == "":
            return default_value

        try:
            number = int(value)

            if number >= minimum:
                return number

            print("Please enter a number greater than or equal to", minimum)

        except ValueError:
            print("Please enter a valid integer.")


# Read a rate between 0 and 1
def get_rate(prompt, default_value):
    while True:
        value = input(prompt + " [" + str(default_value) + "]: ").strip()

        if value == "":
            return default_value

        try:
            number = float(value)

            if 0 <= number <= 1:
                return number

            print("Please enter a value between 0 and 1.")

        except ValueError:
            print("Please enter a valid number.")


# Main program
def main():
    print("Genetic Algorithm - Antenna Frequency Optimization")
    print("=" * 50)

    population_size = get_integer("Population size", 1000, 2)

    generations = get_integer("Number of generations", 10, 1)

    mutation_rate = get_rate("Mutation rate", 0.10)

    crossover_rate = get_rate("Crossover rate", 0.80)

    cellular_program = find_cellular_program()

    # Step 1: Create initial population
    print("\nCreating initial population...")

    population = create_population(population_size)

    # Step 2: Evaluate initial population
    print("Evaluating initial population...")

    evaluated_population = evaluate_population(
        population,
        cellular_program
    )

    best_ever = max(
        evaluated_population,
        key=lambda item: item["fitness"]
    )

    display_result(0, best_ever)

    # Step 3: Create new generations
    for generation in range(1, generations + 1):

        # Selection, crossover and mutation
        population = create_next_generation(
            evaluated_population,
            population_size,
            crossover_rate,
            mutation_rate
        )

        # Evaluate the new generation
        print("\nEvaluating generation", generation)

        evaluated_population = evaluate_population(
            population,
            cellular_program
        )

        # Find the best individual in this generation
        best_current = max(
            evaluated_population,
            key=lambda item: item["fitness"]
        )

        # Keep the best solution found so far
        if best_current["fitness"] > best_ever["fitness"]:
            best_ever = best_current

        display_result(generation, best_current)

    # Display the final best solution
    print("\n" + "=" * 50)
    print("BEST SOLUTION FOUND")

    display_result("Final", best_ever)


if __name__ == "__main__":
    main()
