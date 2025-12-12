import random

# Define shelves and their capacities
shelves = {
    "S1": {"capacity": 8, "type": "checkout"},  # Checkout Display
    "S2": {"capacity": 25, "type": "lower"},     # Lower Shelf
    "S4": {"capacity": 15, "type": "eye-level"}, # Eye-Level Shelf
    "S5": {"capacity": 20, "type": "general"},   # General Aisle Shelf
    "R1": {"capacity": 20, "type": "refrigerated"},  # Refrigerator Zone
    "H1": {"capacity": 10, "type": "hazardous"}     # Hazardous Item Zone
}

# Define products and their attributes
products = {
    "P1": {"name": "Milk", "weight": 5, "category": "dairy", "demand": "high", "perishable": True, "hazardous": False},
    "P2": {"name": "Rice Bag", "weight": 10, "category": "grains", "demand": "medium", "perishable": False, "hazardous": False},
    "P3": {"name": "Frozen Nuggets", "weight": 5, "category": "frozen", "demand": "medium", "perishable": True, "hazardous": False},
    "P4": {"name": "Cereal", "weight": 3, "category": "breakfast", "demand": "high", "perishable": False, "hazardous": False},
    "P5": {"name": "Pasta", "weight": 2, "category": "grains", "demand": "medium", "perishable": False, "hazardous": False},
    "P6": {"name": "Pasta Sauce", "weight": 3, "category": "condiments", "demand": "medium", "perishable": False, "hazardous": False},
    "P7": {"name": "Detergent", "weight": 4, "category": "cleaning", "demand": "low", "perishable": False, "hazardous": True},
    "P8": {"name": "Glass Cleaner", "weight": 5, "category": "cleaning", "demand": "low", "perishable": False, "hazardous": True}
}

# List of product IDs and shelf IDs
product_ids = list(products.keys())
shelf_ids = list(shelves.keys())

# Genetic Algorithm Parameters

POPULATION_SIZE = 50  
GENERATIONS = 100     
MUTATION_RATE = 0.1   
CROSSOVER_RATE = 0.8  


# Helper Functions


def generate_random_solution():
    return [random.choice(shelf_ids) for _ in range(len(product_ids))]

def calculate_fitness(solution):
    
    fitness = 0

    # Track total weight on each shelf
    shelf_weights = {shelf: 0 for shelf in shelf_ids}

    # Track product categories on each shelf
    shelf_categories = {shelf: set() for shelf in shelf_ids}

    perishable_on_non_refrigerated = 0
    hazardous_on_non_hazardous = 0
    high_demand_violations = 0
    complementary_violations = 0
    restocking_violations = 0

    
    for i, shelf in enumerate(solution):
        product_id = product_ids[i]
        product = products[product_id]
        shelf_info = shelves[shelf]

        # Constraint 1: Shelf Capacity & Weight Limit
        shelf_weights[shelf] += product["weight"]
        if shelf_weights[shelf] > shelf_info["capacity"]:
            fitness += 10  

        # Constraint 2: High-Demand Product Accessibility
        if product["demand"] == "high" and shelf_info["type"] not in ["checkout", "eye-level"]:
            high_demand_violations += 1
            fitness += 5  

        # Constraint 3: Product Category Segmentation
        shelf_categories[shelf].add(product["category"])
        if len(shelf_categories[shelf]) > 2:  # Allow up to 2 categories per shelf
            fitness += 3  

        # Constraint 4: Perishable vs. Non-Perishable Separation
        if product["perishable"] and shelf_info["type"] != "refrigerated":
            perishable_on_non_refrigerated += 1
            fitness += 10  

        # Constraint 5: Hazardous and Allergen-Free Zones
        if product["hazardous"] and shelf_info["type"] != "hazardous":
            hazardous_on_non_hazardous += 1
            fitness += 5 

        # Constraint 6: Product Compatibility and Cross-Selling
        if product_id in ["P5", "P6"]:  # Pasta and Pasta Sauce
            if solution[product_ids.index("P5")] != solution[product_ids.index("P6")]:
                complementary_violations += 1
                fitness += 5  

        # Constraint 7: Restocking Efficiency
        if product["weight"] >= 10 and shelf_info["type"] != "lower":
            restocking_violations += 1
            fitness += 5  

    return fitness

def crossover(parent1, parent2):
    
    crossover_point = random.randint(1, len(product_ids) - 1)
    child = parent1[:crossover_point] + parent2[crossover_point:]
    return child

def mutate(solution):
   
    for i in range(len(solution)):
        if random.random() < MUTATION_RATE:
            solution[i] = random.choice(shelf_ids)
    return solution



def genetic_algorithm():
 
   
    population = [generate_random_solution() for _ in range(POPULATION_SIZE)]

    for generation in range(GENERATIONS):
        
        fitness_scores = [calculate_fitness(solution) for solution in population]

        
        new_population = []
        for _ in range(POPULATION_SIZE):
            
            candidate1, candidate2 = random.choices(population, k=2)
            if calculate_fitness(candidate1) < calculate_fitness(candidate2):
                new_population.append(candidate1)
            else:
                new_population.append(candidate2)

        
        for i in range(0, POPULATION_SIZE, 2):
            if random.random() < CROSSOVER_RATE:
                parent1, parent2 = new_population[i], new_population[i + 1]
                child1 = crossover(parent1, parent2)
                child2 = crossover(parent2, parent1)
                new_population[i], new_population[i + 1] = child1, child2

        
        for i in range(POPULATION_SIZE):
            new_population[i] = mutate(new_population[i])

        
        population = new_population

        
        best_fitness = min(fitness_scores)
        print(f"Generation {generation + 1}: Best Fitness = {best_fitness}")

    # Find the best solution in the final population
    best_solution = min(population, key=calculate_fitness)
    return best_solution


best_solution = genetic_algorithm()
print("\nBest Shelf Allocation Solution:")
for i, shelf in enumerate(best_solution):
    print(f"{product_ids[i]} ({products[product_ids[i]]['name']}) -> {shelf}")