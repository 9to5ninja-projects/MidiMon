from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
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
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
app.config['LIBRARY_PATH'] = r"E:\MidiMon\data\LakhLibrary"
app.config['PARTY_FILE'] = r"E:\MidiMon\data\user_party.json"

# Initialize Party Manager
party_manager = PartyManager(app.config['PARTY_FILE'])

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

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
        file.save(filepath)
        
        try:
            # Convert Audio to MIDI if needed
            if ext in {'.mp3', '.wav', '.ogg'}:
                converter = AudioToMidiConverter()
                midi_filename = os.path.splitext(filename)[0] + ".mid"
                midi_filepath = os.path.join(app.config['UPLOAD_FOLDER'], midi_filename)
                
                success = converter.convert(filepath, midi_filepath)
                if not success:
                    return jsonify({'error': 'Audio conversion failed'}), 500
                
                # Clean up original audio file to save space
                os.remove(filepath)
                
                # Point to the new MIDI file for analysis
                filepath = midi_filepath
                filename = midi_filename

            # Analyze
            genome = MidiGenome(filepath)
            features = genome.analyze()
            
            if not features:
                return jsonify({'error': 'Failed to analyze MIDI file'}), 500
                
            # Classify
            taxonomist = Taxonomist()
            creature = taxonomist.classify(features)
            
            # Visualize
            visualizer = Visualizer()
            traits = visualizer.generate_traits(features, creature['type'])
            creature['visuals'] = traits
            
            # Clean up MIDI file (optional, maybe keep it for the session?)
            # os.remove(filepath) 
            
            return jsonify(creature)
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
            
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/breed', methods=['POST'])
def breed():
    data = request.json
    parent1_rel_path = data.get('parent1')
    parent2_rel_path = data.get('parent2')
    
    if not parent1_rel_path or not parent2_rel_path:
        return jsonify({'error': 'Missing parents'}), 400
        
    # Resolve full paths
    # Note: parent paths in JSON are relative to output_dir (E:\MidiMon\data\LakhLibrary)
    p1_path = os.path.join(app.config['LIBRARY_PATH'], parent1_rel_path)
    p2_path = os.path.join(app.config['LIBRARY_PATH'], parent2_rel_path)
    
    if not os.path.exists(p1_path) or not os.path.exists(p2_path):
        return jsonify({'error': 'Parent files not found'}), 404
        
    try:
        # Breed
        engine = MutationEngine()
        offspring_path = os.path.join(app.config['UPLOAD_FOLDER'], 'offspring.mid')
        
        # Use the mutation engine to breed
        success = engine.breed(p1_path, p2_path, offspring_path)
        
        if not success:
            return jsonify({'error': 'Breeding failed'}), 500
            
        # Analyze Offspring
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
        return jsonify({'message': 'Removed from party!'})
    else:
        return jsonify({'error': 'Invalid index'}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)
