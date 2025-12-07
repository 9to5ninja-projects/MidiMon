import json

def inspect_outlier():
    target_id = "f7b41341a20201f860cb375ed204d09d.mid"
    path = r"E:\MidiMon\data\LakhLibrary\pokedex.json"
    
    try:
        with open(path, 'r') as f:
            data = json.load(f)
            
        creature = next((c for c in data if c['genome']['filename'] == target_id), None)
        
        if creature:
            print(json.dumps(creature, indent=2))
        else:
            print("Creature not found.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_outlier()
