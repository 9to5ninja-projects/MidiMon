import json
import os
import numpy as np
import matplotlib.pyplot as plt

def analyze_distribution(pokedex_path):
    if not os.path.exists(pokedex_path):
        print("Pokedex not found.")
        return

    with open(pokedex_path, 'r') as f:
        data = json.load(f)

    complexities = []
    entropies = []
    types = {}

    print(f"Analyzing {len(data)} creatures...")

    for creature in data:
        genome = creature.get('genome', {})
        c_type = creature.get('type', 'Unknown')
        
        comp = genome.get('melodic_complexity', 0)
        ent = genome.get('rhythmic_entropy', 0)
        
        complexities.append(comp)
        entropies.append(ent)
        
        types[c_type] = types.get(c_type, 0) + 1

    print("\n--- Type Distribution ---")
    for t, c in types.items():
        print(f"{t}: {c}")

    print("\n--- Feature Stats ---")
    print(f"Melodic Complexity: Mean={np.mean(complexities):.4f}, Max={np.max(complexities):.4f}, Min={np.min(complexities):.4f}")
    print(f"Rhythmic Entropy:   Mean={np.mean(entropies):.4f}, Max={np.max(entropies):.4f}, Min={np.min(entropies):.4f}")
    
    # Percentiles
    print(f"Complexity 90th percentile: {np.percentile(complexities, 90):.4f}")
    print(f"Entropy 90th percentile:    {np.percentile(entropies, 90):.4f}")

if __name__ == "__main__":
    analyze_distribution(r"E:\MidiMon\data\LakhLibrary\pokedex.json")
