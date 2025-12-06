import argparse
import json
import sys
import os
from midimon.core.genome import MidiGenome
from midimon.core.taxonomy import Taxonomist
from midimon.core.visuals import Visualizer

def analyze_file(file_path):
    """Analyzes a single MIDI file and prints the creature details."""
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return

    print(f"Analyzing {file_path}...")
    genome = MidiGenome(file_path)
    features = genome.analyze()
    
    if features:
        taxonomist = Taxonomist()
        creature = taxonomist.classify(features)
        
        visualizer = Visualizer()
        traits = visualizer.generate_traits(features, creature['type'])
        
        print("\n🎵 MIDI GENOME EXTRACTED 🎵")
        print("-" * 30)
        print(f"File: {features['filename']}")
        print(f"Tempo: {features['tempo']:.1f} BPM")
        print(f"Key: {features['key_signature']}")
        print("-" * 30)
        
        print(f"\n🐉 CREATURE GENERATED: {creature['type'].upper()} TYPE")
        print("-" * 30)
        print(f"Appearance: A {traits['size']}x size {traits['shape']} creature.")
        print(f"Color: {traits['color']} | Aura: {traits['aura']}")
        print(f"Features: {traits['limbs']} limbs, {traits['eyes']} eyes.")
        print("-" * 30)
        
        for stat, value in creature['stats'].items():
            bar = "█" * (value // 10)
            print(f"{stat:<10} : {value:>3} {bar}")
        print("-" * 30)
        
        # print(json.dumps(creature, indent=4))
    else:
        print("Failed to analyze file.")

def scan_directory(dir_path, output_file):
    """Scans a directory for MIDI files and saves the results to a JSON file."""
    if not os.path.exists(dir_path):
        print(f"Error: Directory not found: {dir_path}")
        return

    results = {}
    midi_files = []
    for root, _, files in os.walk(dir_path):
        for file in files:
            if file.lower().endswith(('.mid', '.midi')):
                midi_files.append(os.path.join(root, file))

    print(f"Found {len(midi_files)} MIDI files. Processing...")
    
    taxonomist = Taxonomist()
    visualizer = Visualizer()
    
    for i, file_path in enumerate(midi_files):
        try:
            genome = MidiGenome(file_path)
            features = genome.analyze()
            if features:
                creature = taxonomist.classify(features)
                traits = visualizer.generate_traits(features, creature['type'])
                creature['visuals'] = traits
                results[os.path.basename(file_path)] = creature
            
            if (i + 1) % 10 == 0:
                print(f"Processed {i + 1}/{len(midi_files)}")
        except Exception as e:
            print(f"Error processing {file_path}: {e}")

    with open(output_file, 'w') as f:
        json.dump(results, f, indent=4)
    
    print(f"Analysis complete. Results saved to {output_file}")

def main():
    parser = argparse.ArgumentParser(description="MidiMon CLI - Analyze MIDI files")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze a single MIDI file")
    analyze_parser.add_argument("file", help="Path to the MIDI file")

    # Scan command
    scan_parser = subparsers.add_parser("scan", help="Scan a directory of MIDI files")
    scan_parser.add_argument("directory", help="Path to the directory to scan")
    scan_parser.add_argument("--output", "-o", default="creatures.json", help="Output JSON file")

    args = parser.parse_args()

    if args.command == "analyze":
        analyze_file(args.file)
    elif args.command == "scan":
        scan_directory(args.directory, args.output)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
