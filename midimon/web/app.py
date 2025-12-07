from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
import shutil
from werkzeug.utils import secure_filename
from midimon.core.genome import MidiGenome
from midimon.core.taxonomy import Taxonomist
from midimon.core.visuals import Visualizer
from midimon.core.mutation import MutationEngine
from midimon.core.battle import BattleArena
from midimon.tools.audio_converter import AudioToMidiConverter
from midimon.core.party import PartyManager

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max
app.config['LIBRARY_PATH'] = r"E:\MidiMon\data\LakhLibrary"
app.config['DB_PATH'] = r"E:\MidiMon\data\midimon.db"
app.config['STORAGE_PATH'] = r"E:\MidiMon\data\storage\midi"

# Initialize Party Manager
party_manager = PartyManager(app.config['DB_PATH'])

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['STORAGE_PATH'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/library')
def get_library():
    pokedex_path = os.path.join(app.config['LIBRARY_PATH'], "pokedex.json")
    if os.path.exists(pokedex_path):
        with open(pokedex_path, 'r') as f:
            return jsonify(json.load(f))
    return jsonify([])

@app.route('/library/midi/<path:filename>')
def serve_midi(filename):
    return send_from_directory(os.path.join(app.config['LIBRARY_PATH'], "Library"), filename)

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    allowed_extensions = {'.mid', '.midi', '.mp3', '.wav', '.ogg'}
    ext = os.path.splitext(file.filename)[1].lower()
    
    if file and ext in allowed_extensions:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        print(f"Saving file to {filepath}") # Debug
        file.save(filepath)
        
        try:
            # Convert Audio to MIDI if needed
            if ext in {'.mp3', '.wav', '.ogg'}:
                print(f"Converting audio: {filename}") # Debug
                converter = AudioToMidiConverter()
                midi_filename = os.path.splitext(filename)[0] + ".mid"
                midi_filepath = os.path.join(app.config['UPLOAD_FOLDER'], midi_filename)
                
                success = converter.convert(filepath, midi_filepath)
                print(f"Conversion result: {success}") # Debug
                
                # Delete original audio file immediately to save space
                try:
                    os.remove(filepath)
                    print(f"Deleted original audio: {filepath}")
                except Exception as e:
                    print(f"Failed to delete audio: {e}")

                if not success:
                    return jsonify({'error': 'Audio conversion failed'}), 500
                
                # Point to the new MIDI file for analysis
                filepath = midi_filepath
                filename = midi_filename

            # Analyze
            print(f"Analyzing MIDI: {filepath}") # Debug
            genome = MidiGenome(filepath)
            features = genome.analyze()
            print(f"Features extracted: {features is not None}") # Debug
            
            if not features:
                return jsonify({'error': 'Failed to analyze MIDI file'}), 500
                
            # Classify
            taxonomist = Taxonomist()
            creature = taxonomist.classify(features)
            print(f"Classified as: {creature['type']}") # Debug
            
            # Visualize
            visualizer = Visualizer()
            traits = visualizer.generate_traits(features, creature['type'])
            creature['visuals'] = traits
            
            # Add temporary path to creature data so we can find it later
            creature['temp_path'] = filepath
            
            return jsonify(creature)
            
        except Exception as e:
            print(f"Error in analyze: {e}") # Debug
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500
            
    return jsonify({'error': 'Invalid file type'}), 400


@app.route('/breed', methods=['POST'])
def breed():
    data = request.json
    
    # Support breeding from Party (indices) or direct paths
    p1_idx = data.get('parent1_index')
    p2_idx = data.get('parent2_index')
    
    p1_path = None
    p2_path = None
    
    if p1_idx is not None and p2_idx is not None:
        party = party_manager.get_party()
        if 0 <= p1_idx < len(party) and 0 <= p2_idx < len(party):
            p1_data = party[p1_idx]
            p2_data = party[p2_idx]
            
            # Use midi_path from DB
            p1_path = p1_data.get('midi_path')
            if not p1_path or not os.path.exists(p1_path):
                # Fallback to genome path
                p1_path = p1_data['genome'].get('filepath')
                
            p2_path = p2_data.get('midi_path')
            if not p2_path or not os.path.exists(p2_path):
                p2_path = p2_data['genome'].get('filepath')
    else:
        # Legacy/Direct path support
        parent1_rel_path = data.get('parent1')
        parent2_rel_path = data.get('parent2')
        if parent1_rel_path and parent2_rel_path:
            p1_path = os.path.join(app.config['LIBRARY_PATH'], parent1_rel_path)
            p2_path = os.path.join(app.config['LIBRARY_PATH'], parent2_rel_path)

    if not p1_path or not p2_path or not os.path.exists(p1_path) or not os.path.exists(p2_path):
        return jsonify({'error': 'Parent files not found'}), 404
        
    try:
        # Breed
        engine = MutationEngine()
        
        # Generate a unique name for the offspring
        # Simple mashup: First half of P1 + Last half of P2
        p1_name = os.path.splitext(os.path.basename(p1_path))[0]
        p2_name = os.path.splitext(os.path.basename(p2_path))[0]
        
        # Basic string splicing for name
        half1 = p1_name[:len(p1_name)//2]
        half2 = p2_name[len(p2_name)//2:]
        child_name = f"{half1}{half2}_child.mid"
        child_name = secure_filename(child_name)
        
        offspring_path = os.path.join(app.config['UPLOAD_FOLDER'], child_name)
        
        # Use the mutation engine to breed
        success = engine.breed(p1_path, p2_path, offspring_path)
        
        if success:
            # Analyze the new child
            genome = MidiGenome(offspring_path)
            features = genome.analyze()
            
            taxonomist = Taxonomist()
            creature = taxonomist.classify(features)
            
            visualizer = Visualizer()
            traits = visualizer.generate_traits(features, creature['type'])
            creature['visuals'] = traits
            
            # Add temp path for saving
            creature['temp_path'] = offspring_path
            
            return jsonify(creature)
        else:
            return jsonify({'error': 'Breeding failed'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500
        genome = MidiGenome(offspring_path)
        features = genome.analyze()
        
        taxonomist = Taxonomist()
        creature = taxonomist.classify(features)
        
        visualizer = Visualizer()
        traits = visualizer.generate_traits(features, creature['type'])
        creature['visuals'] = traits
        
        return jsonify(creature)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def get_pokedex():
    pokedex_path = os.path.join(app.config['LIBRARY_PATH'], "pokedex.json")
    if os.path.exists(pokedex_path):
        with open(pokedex_path, 'r') as f:
            return json.load(f)
    return []

@app.route('/battle', methods=['POST'])
def battle():
    data = request.json
    f1_name = data.get('fighter1')
    f2_name = data.get('fighter2')
    
    if not f1_name or not f2_name:
        return jsonify({'error': 'Missing fighters'}), 400
        
    pokedex = get_pokedex()
    
    # Find fighters
    f1 = next((c for c in pokedex if c['genome']['filename'] == f1_name), None)
    f2 = next((c for c in pokedex if c['genome']['filename'] == f2_name), None)
    
    if not f1 or not f2:
        return jsonify({'error': 'Fighters not found in library'}), 404
        
    arena = BattleArena()
    log, winner = arena.fight(f1, f2)
    
    return jsonify({
        'log': log,
        'winner': winner
    })

@app.route('/party', methods=['GET'])
def get_party():
    return jsonify(party_manager.get_party())

@app.route('/party/add', methods=['POST'])
def add_to_party():
    creature = request.json
    if not creature:
        return jsonify({'error': 'No creature data provided'}), 400
    
    # Handle file persistence
    # If the creature has a 'temp_path' (from analyze), move it to storage
    temp_path = creature.get('temp_path')
    if temp_path and os.path.exists(temp_path):
        filename = os.path.basename(temp_path)
        new_path = os.path.join(app.config['STORAGE_PATH'], filename)
        
        # Move file
        try:
            shutil.move(temp_path, new_path)
            creature['midi_path'] = new_path
            creature['genome']['filepath'] = new_path # Update genome path too
            # Remove temp_path from stored data
            del creature['temp_path']
        except Exception as e:
            print(f"Failed to move file: {e}")
            # Fallback: keep pointing to temp (risky) or fail
            creature['midi_path'] = temp_path
    elif creature.get('genome', {}).get('filepath'):
        # Already has a path (maybe from breeding or library)
        creature['midi_path'] = creature['genome']['filepath']

    success = party_manager.add_creature(creature)
    if success:
        return jsonify({'message': 'Added to party!'})
    else:
        return jsonify({'error': 'Creature already in party'}), 409

@app.route('/party/remove', methods=['POST'])
def remove_from_party():
    data = request.json
    index = data.get('index')
    if index is None:
        return jsonify({'error': 'No index provided'}), 400
    
    success = party_manager.remove_creature(index)
    if success:
        return jsonify({'message': 'Removed from party'})
    else:
        return jsonify({'error': 'Failed to remove'}), 500
        
    success = party_manager.remove_creature(index)
    if success:
        return jsonify({'message': 'Removed from party!'})
    else:
        return jsonify({'error': 'Invalid index'}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)
