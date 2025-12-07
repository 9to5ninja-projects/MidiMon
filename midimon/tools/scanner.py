import os
import json
import shutil
import argparse
from tqdm import tqdm
from concurrent.futures import ProcessPoolExecutor, as_completed
from midimon.core.genome import MidiGenome
from midimon.core.taxonomy import Taxonomist
from midimon.core.visuals import Visualizer
import numpy as np
import warnings

class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NumpyEncoder, self).default(obj)

def process_single_file(args):
    """
    Worker function to process a single MIDI file.
    Args:
        args: tuple (file_path, output_dir)
    Returns:
        dict: Result dictionary with 'success', 'creature', 'error'
    """
    # Suppress all warnings in worker process
    warnings.simplefilter("ignore")
    
    file_path, output_dir = args
    try:
        # Initialize tools locally for each process to avoid pickling issues
        taxonomist = Taxonomist()
        visualizer = Visualizer()
        
        # 1. Analyze
        genome = MidiGenome(file_path)
        features = genome.analyze()
        
        if not features:
            return {'success': False, 'error': 'Analysis failed'}
        
        # 2. Classify
        creature = taxonomist.classify(features)
        creature_type = creature['type']
        
        # 3. Visualize
        traits = visualizer.generate_traits(features, creature_type)
        creature['visuals'] = traits
        
        # 4. Organize
        # Copy file to organized folder: output/Type/Key/filename
        key_folder = features.get('key_signature', 'Unknown').replace(' ', '_')
        dest_folder = os.path.join(output_dir, "Library", creature_type, key_folder)
        os.makedirs(dest_folder, exist_ok=True)
        
        filename = os.path.basename(file_path)
        dest_path = os.path.join(dest_folder, filename)
        
        # If file already exists, skip copy (avoids PermissionError on read-only files)
        if not os.path.exists(dest_path):
            shutil.copy2(file_path, dest_path)
        
        # Add path to creature data
        creature['path'] = os.path.relpath(dest_path, output_dir)
        
        return {'success': True, 'creature': creature}
        
    except Exception as e:
        return {'success': False, 'error': f"{os.path.basename(file_path)}: {str(e)}"}

class LakhScanner:
    """
    Scans the Lakh MIDI Dataset, analyzes files, and organizes them into a structured library.
    """
    
    def __init__(self, input_dir, output_dir):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.stats = {
            "processed": 0,
            "failed": 0,
            "types": {}
        }

    def scan(self, limit=None, workers=None):
        """
        Main scan loop.
        """
        print(f"Scanning {self.input_dir}...")
        
        # Create output structure
        self._create_structure()
        
        # Collect all MIDI files
        midi_files = []
        for root, _, files in os.walk(self.input_dir):
            for file in files:
                if file.lower().endswith(('.mid', '.midi')):
                    midi_files.append(os.path.join(root, file))
        
        print(f"Found {len(midi_files)} MIDI files.")

        # Load existing catalog to resume
        pokedex_path = os.path.join(self.output_dir, "pokedex.json")
        pokedex_log_path = os.path.join(self.output_dir, "pokedex.jsonl")
        
        creature_catalog = []
        processed_filenames = set()
        
        # 1. Load main JSON
        if os.path.exists(pokedex_path):
            try:
                with open(pokedex_path, 'r') as f:
                    creature_catalog = json.load(f)
                    processed_filenames = {c['genome']['filename'] for c in creature_catalog}
                print(f"Loaded {len(creature_catalog)} creatures from pokedex.json.")
            except Exception as e:
                print(f"Could not load existing pokedex: {e}")

        # 2. Load incremental JSONL
        if os.path.exists(pokedex_log_path):
            print("Loading incremental progress from pokedex.jsonl...")
            try:
                with open(pokedex_log_path, 'r') as f:
                    for line in f:
                        if line.strip():
                            try:
                                c = json.loads(line)
                                creature_catalog.append(c)
                                processed_filenames.add(c['genome']['filename'])
                            except json.JSONDecodeError:
                                continue
                print(f"Total creatures after incremental load: {len(creature_catalog)}")
            except Exception as e:
                print(f"Error reading incremental log: {e}")

        # Filter out processed files
        files_to_process = [f for f in midi_files if os.path.basename(f) not in processed_filenames]
        print(f"Skipping {len(processed_filenames)} files. {len(files_to_process)} remaining.")
        
        if limit:
            files_to_process = files_to_process[:limit]
            print(f"Processing next {limit} files.")

        # Prepare arguments for workers
        worker_args = [(f, self.output_dir) for f in files_to_process]
        
        # Use ProcessPoolExecutor for parallel processing
        # Default workers = None (uses os.cpu_count())
        print(f"Starting parallel processing with {workers if workers else os.cpu_count()} workers...")
        
        # Error log path
        error_log_path = os.path.join(self.output_dir, "scan_errors.log")
        
        with ProcessPoolExecutor(max_workers=workers) as executor:
            # Submit all tasks
            future_to_file = {executor.submit(process_single_file, arg): arg[0] for arg in worker_args}
            
            # Open both logs
            with open(error_log_path, "a") as error_log, open(pokedex_log_path, "a") as jsonl_log:
                # Use as_completed to process results as they finish, regardless of order
                for i, future in tqdm(enumerate(as_completed(future_to_file)), total=len(files_to_process), desc="Analyzing Genomes"):
                    try:
                        # Add a timeout to prevent infinite hangs on a single file result retrieval
                        # Note: This doesn't kill the worker, but prevents main loop from freezing forever
                        res = future.result(timeout=60)
                        
                        if res['success']:
                            creature = res['creature']
                            creature_catalog.append(creature)
                            
                            # Write to JSONL immediately
                            jsonl_log.write(json.dumps(creature, cls=NumpyEncoder) + "\n")
                            jsonl_log.flush()
                            
                            # Update stats
                            self.stats["processed"] += 1
                            c_type = creature['type']
                            self.stats["types"][c_type] = self.stats["types"].get(c_type, 0) + 1
                        else:
                            self.stats["failed"] += 1
                            if 'error' in res:
                                error_log.write(f"Failed: {res.get('error')}\n")
                                error_log.flush()
                    except Exception as exc:
                        self.stats["failed"] += 1
                        error_log.write(f"Worker Exception/Timeout: {exc}\n")
                        error_log.flush()
                    
                    # We no longer need to save the full catalog periodically
                    # The JSONL file is our safety net.
                    # We can save the full JSON at the very end.

        # Final Save (Merge)
        print("Saving full pokedex.json...")
        self._save_catalog(creature_catalog)
        
        # Optional: Clear JSONL if save was successful to save space? 
        # For now, keep it as backup.

        # Final Save
        self._save_catalog(creature_catalog)
            
        self._print_summary()

    def _save_catalog(self, catalog):
        with open(os.path.join(self.output_dir, "pokedex.json"), 'w') as f:
            json.dump(catalog, f, indent=4, cls=NumpyEncoder)


    def _create_structure(self):
        """Creates the output directory structure."""
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "Library"), exist_ok=True)
        
        # Create Type folders
        from midimon.core.constants import CREATURE_TYPES
        for c_type in CREATURE_TYPES:
            os.makedirs(os.path.join(self.output_dir, "Library", c_type), exist_ok=True)

    def _print_summary(self):
        print("\n" + "="*30)
        print("SCAN COMPLETE")
        print("="*30)
        print(f"Processed: {self.stats['processed']}")
        print(f"Failed:    {self.stats['failed']}")
        print("-" * 30)
        print("Creature Types Found:")
        for c_type, count in self.stats["types"].items():
            print(f"{c_type:<15}: {count}")
        print("="*30)
        print(f"Data saved to {self.output_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MidiMon Lakh Scanner")
    parser.add_argument("--input", "-i", required=True, help="Input directory (Lakh Dataset)")
    parser.add_argument("--output", "-o", required=True, help="Output directory for organized library")
    parser.add_argument("--limit", "-l", type=int, help="Limit number of files to process")
    parser.add_argument("--workers", "-w", type=int, help="Number of worker processes (default: CPU count)")
    
    args = parser.parse_args()
    
    scanner = LakhScanner(args.input, args.output)
    scanner.scan(limit=args.limit, workers=args.workers)
