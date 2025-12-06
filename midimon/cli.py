import argparse
import json
import sys
import os
from midimon.core.genome import MidiGenome

def analyze_file(file_path):
    """Analyzes a single MIDI file and prints the genome."""
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return

    print(f"Analyzing {file_path}...")
    genome = MidiGenome(file_path)
    features = genome.analyze()
    
    if features:
        print(json.dumps(features, indent=4))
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
    
    for i, file_path in enumerate(midi_files):
        try:
            genome = MidiGenome(file_path)
            features = genome.analyze()
            if features:
                results[os.path.basename(file_path)] = features
            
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
