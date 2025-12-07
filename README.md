# 🎵 MidiMon - MIDI Monster Evolution Engine

Transform MIDI files into living, breathing digital creatures. Each song becomes a unique monster with stats, abilities, and evolutionary potential derived from its musical DNA.

## 🧬 Core Concepts

### MIDI Genome
Every MIDI file has a unique "fingerprint" extracted from:
- **Tempo** → Creature speed/agility
- **Key Signature** → Elemental affinity
- **Note Density** → Physical size/HP
- **Melodic Complexity** → Intelligence/Special Attack
- **Rhythmic Entropy** → Unpredictability/Evasion
- **Instrument Palette** → Body type and abilities
- **Dynamics Range** → Attack power variance

### Creature Types
Based on musical clustering, creatures fall into types:
- 🔥 **Percussive** - Drum-heavy, high attack
- 💧 **Harmonic** - Chord-rich, defensive
- ⚡ **Melodic** - Lead-focused, fast
- 🌿 **Ambient** - Sparse, high HP regen
- 🌑 **Dissonant** - Atonal, unpredictable
- ✨ **Symphonic** - Multi-instrument, balanced

### Evolution & Breeding
- **Mutation**: Alter MIDI data to create variants
- **Breeding**: Combine two MIDI files into offspring
- **Training**: Quantize/compress to boost stats

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Analyze a single MIDI file
python -m midimon.cli analyze path/to/song.mid

# Scan your Lakh dataset (Parallel Processing)
python -m midimon.tools.scanner -i "E:/lmd_full" -o "E:/MidiMon/data/LakhLibrary" -w 8

# Start the web interface
python -m midimon.web.app
```

## 📁 Project Structure

```
MidiMon/
├── data/               # Data storage
│   └── LakhLibrary/    # Organized creature library
├── midimon/
│   ├── core/           # Core logic (Genome, Taxonomy, Mutation)
│   ├── tools/          # Batch processing tools (Scanner)
│   └── web/            # Flask web interface
```
├── midimon/
│   ├── core/
│   │   ├── genome.py      # MIDI feature extraction
│   │   ├── creature.py    # Creature generation from genome
│   │   ├── mutation.py    # MIDI mutation engine
│   │   └── taxonomy.py    # Type classification system
│   ├── web/
│   │   ├── app.py         # Flask web server
│   │   ├── templates/     # HTML templates
│   │   └── static/        # CSS/JS assets
│   └── cli.py             # Command-line interface
├── data/
│   └── creatures.json     # Analyzed creature database
├── tests/
└── requirements.txt
```

## 🎮 Features

### MIDI Archaeology
Explore your collection as a fossil record:
- Map evolutionary trees by melodic similarity
- Find rare specimens (unusual time signatures, rare progressions)
- Detect genre clusters and cross-contamination

### Creature Combat
- Type advantages based on musical relationships
- Stats derived from actual audio properties
- "Absorb" traits from defeated creatures

### MIDI Alchemy
- **Transmute**: Apply genre transformation rules
- **Distill**: Extract pure melodic/rhythmic essences
- **Catalyze**: Add patterns to remix existing files

## 🔬 Technical Details

### Feature Vector (Genome)
```python
{
    "tempo": 128.0,
    "tempo_stability": 0.95,
    "key": "C major",
    "key_confidence": 0.87,
    "time_signature": [4, 4],
    "note_count": 2847,
    "unique_pitches": 42,
    "pitch_range": 48,
    "avg_pitch": 64.5,
    "pitch_std": 12.3,
    "avg_velocity": 85,
    "velocity_range": 90,
    "note_density": 8.5,
    "melodic_complexity": 0.65,
    "rhythmic_entropy": 0.42,
    "instruments": [0, 25, 33, 48],
    "track_count": 6,
    "duration_seconds": 234.5,
    "polyphony_avg": 4.2
}
```

## 📊 Lakh Dataset Integration

With 176,000+ MIDI files, you can:
1. Build a complete creature taxonomy
2. Discover natural genre clusters
3. Find legendary rare specimens
4. Map the evolution of digital music

## License

MIT - Go make something awesome! 🎵🐉
