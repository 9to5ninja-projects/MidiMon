from flask import Flask, render_template, request, jsonify
import os
from werkzeug.utils import secure_filename
from midimon.core.genome import MidiGenome
from midimon.core.taxonomy import Taxonomist
from midimon.core.visuals import Visualizer

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and (file.filename.endswith('.mid') or file.filename.endswith('.midi')):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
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
            
            # Clean up
            os.remove(filepath)
            
            return jsonify(creature)
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
            
    return jsonify({'error': 'Invalid file type'}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)
