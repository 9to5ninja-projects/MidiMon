# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial project structure created.
- `README.md` with project overview, core concepts, and quick start guide.
- `DESIGN.md` containing comprehensive design document, roadmap, and game mechanics (consolidated from brainstorming sessions).
- `requirements.txt` listing Python dependencies.
- `midimon` package structure initialized.
- Git repository initialized with remote origin.
- **Phase 1 Complete:**
    - `midimon.core.genome.MidiGenome` class implemented for feature extraction (Tempo, Key, Density, Complexity, Entropy).
    - `midimon.cli` tool created for single-file analysis and directory scanning.
    - Unit tests added in `tests/test_genome.py`.
- **Phase 1.5 Refinements:**
    - Added `midimon.core.constants` for Instrument Family mappings.
    - Integrated `music21` for robust Key Signature detection.
    - Enhanced `MidiGenome` to extract Instrument Family distribution.
- **Phase 2 Start (Taxonomy):**
    - Implemented `midimon.core.taxonomy.Taxonomist` to classify creatures into 6 types (Percussive, Harmonic, Melodic, Ambient, Dissonant, Symphonic).
    - Added Stat Calculation logic based on genome features (HP, Attack, Defense, Speed, Sp. Atk, Sp. Def).
    - Created `midimon.core.visuals.Visualizer` to generate visual traits (Color, Shape, Aura, Limbs).
    - Updated `midimon.cli` to display full Creature Card (Type + Stats + Visuals) and include visuals in JSON scan output.
    - Verified with real Lakh MIDI dataset files.
- **Phase 3 Start (Web Interface):**
    - Created Flask application `midimon.web.app` to handle MIDI uploads and analysis.
    - Built responsive HTML/CSS frontend with Drag & Drop support.
    - Implemented dynamic creature visualization using CSS/JS based on `Visualizer` traits (Color, Shape, Aura).
    - Added animated stat bars and detailed creature description to the web UI.
