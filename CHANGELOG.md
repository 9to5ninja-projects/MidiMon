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
- **Phase 4 (Battle & Scale):**
    - **Battle System:**
        - Implemented `BattleArena` engine with turn-based combat logic.
        - Added Type Effectiveness chart (Rock-Paper-Scissors mechanics).
        - Added `/battle` API endpoint.
        - Added Battle UI tab with fighter selection and real-time battle log.
        - Added dynamic HP bars and damage feedback in the UI.
    - **Scanner Improvements:**
        - Implemented incremental saving (`pokedex.jsonl`) to prevent I/O freezing on large datasets.
        - Added `scan_errors.log` for dedicated error tracking.
        - Added robust error handling to skip read-only/existing files.
        - Switched to `as_completed` for non-blocking progress updates.
    - **Visuals:**
        - Added "Pulse" animation to creature sprites based on Tempo.
    - **Taxonomy & Stats:**
        - Recalibrated Speed stat calculation (normalized tempo range).
        - Adjusted "Dissonant" type thresholds to better capture outliers.
- **Phase 5 (Audio Gateway & Party System):**
    - **Audio Gateway:**
        - Added support for `.mp3`, `.wav`, and `.ogg` files via `librosa`.
        - Implemented `AudioToMidiConverter` with smart instrument mapping (Bass/Piano/Flute based on pitch).
        - Added "Smart Drum Logic": Generates drums for percussive tracks but suppresses them for melodic/vocal tracks.
    - **New Creature Type: Glitch:**
        - Added "Glitch" type for chaotic/noisy audio sources (High Density + High Complexity).
        - Added "Glass Cannon" stat distribution (High Atk/Sp.Atk, Low HP/Def).
        - Added "Recoil" battle mechanic: Glitch creatures have a chance to damage themselves when attacking.
        - Added "Glitchy" visual shape and "Chaotic Glitch" aura with CSS animations.
    - **Party System:**
        - Implemented `PartyManager` for persistent storage (`user_party.json`).
        - Added "My Party" tab to the web UI.
        - Added "Save to Party" and "Release" functionality.
    - **Breeding System:**
        - Implemented `MutationEngine` for combining two MIDI genomes.
        - Added `/breed` endpoint supporting both Party members and Library files.
        - Added Breeding UI with "Slot" selection system.
        - Implemented "Offspring" generation with combined names and traits.
    - **Infrastructure & Storage:**
        - **Database Migration:** Replaced JSON-based party storage with SQLite (`midimon.db`) for scalability.
        - **Smart File Management:**
            - Implemented "Transient" analysis: Audio files are converted to MIDI and immediately deleted to save space.
            - Implemented "Permanent" storage: MIDI files are moved from `uploads/` to `data/storage/midi/` only when saved to Party.
        - Increased web server upload limit to 100MB.
        - Added `test_librosa_simple.py` for environment verification.

