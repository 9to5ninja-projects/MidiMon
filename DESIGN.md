# MidiMon Design Document & Roadmap

## 🌟 Vision
MidiMon treats the Lakh MIDI Dataset (~176,000 files) as a massive digital ecosystem. It transforms MIDI files into unique digital creatures ("MidiMons") with stats, abilities, and evolutionary potential derived directly from their musical DNA.

## 🧬 Core Mechanics

### 1. The MIDI Genome Project
Every MIDI file generates a unique feature vector acting as its DNA.
**Core Attributes:**
- **Tempo** → Speed/Agility
- **Key Signature** → Elemental Affinity (e.g., C Major = Grass, F# Minor = Fire/Volcanic)
- **Note Density** → Physical Size/HP
- **Melodic Complexity** → Intelligence/Special Attack
- **Rhythmic Entropy** → Evasion/Unpredictability
- **Instrument Palette** → Body Type/Abilities
- **Dynamics Range** → Attack Power Variance

### 2. The Audio Gateway (New)
*From Sound to System.*
The primary input method is no longer just existing MIDI files, but **any audio source**.
- **The "Spark" Mechanism:** Players record a sound (humming, clapping, street noise) or upload an MP3.
- **Audio-to-MIDI Conversion:**
    - **Pitch Detection (FFT):** Converts melody to note events.
    - **Onset Detection:** Converts rhythm to note starts.
    - **Artifacts as Features:** Conversion errors (glitches, noise) are preserved and treated as "Wild" or "Chaos" traits.
- **Chaos Theory:**
    - **Clean Audio (Humming):** Results in structured, "Harmonic" or "Melodic" creatures.
    - **Speech/Rhythm:** Results in "Percussive" creatures.
    - **Noise/Static:** Results in "Dissonant" or "Glitch" type creatures (High Complexity, High Density).

### 3. Creature Taxonomy & Combat
Creatures are classified into types based on musical clustering.

**Types & Advantages:**
- 🔥 **Percussive (Rhythm):** Strong vs. Harmonic. High Attack.
- 💧 **Harmonic (Chords):** Strong vs. Melodic. High Defense.
- ⚡ **Melodic (Lead):** Strong vs. Ambient. High Speed/Special Attack.
- 🌿 **Ambient (Texture):** Strong vs. Percussive. High HP/Regen.
- 🌑 **Dissonant (Atonal):** Wildcard. Strong vs. Symphonic? Self-damaging?
- 👾 **Glitch (Artifact):** (New) Born from messy audio conversion. High stats but unstable (confused/hurts self).
- ✨ **Symphonic (Orchestral):** Balanced/Legendary. Strong vs. Dissonant.

**Combat Logic:**
- **Signature Moves:** Derived from strongest musical features (e.g., "Crescendo Burst" for high dynamic range).
- **Battle Flow:** Turn-based or real-time, influenced by song tempo.

### 3. MIDI Alchemy & Evolution
A system to combine and transform MIDI files.
- **Transmutation:** Change genre (e.g., Pop → Jazz) via transformation rules (swing, re-harmonization).
- **Distillation:** Extract specific tracks (Bass, Melody) as "Essence" items.
- **Catalysts:** Add drum patterns or motifs to existing songs to "Remix" them.
- **Breeding:** Combine two MIDI files to create offspring.
    - **Visual Interpolation:** Offspring visually blends parents.
    - **Name Mashups:** "Bohemian Rhapsody" + "Sandstorm" → "Bohemian Sandrhappy".
    - **Audio Preview:** Play a preview of the bred MIDI when the egg hatches.
- **Mutation:** Randomly alter MIDI data (pitch shift, instrument swap) to create variants.
- **Reverse Generation:** Design a creature → Get a MIDI file.
    - Player specifies traits (Fast, Metallic, Minor-key).
    - System generates a MIDI matching those parameters.

## 🎮 Game Modes (Concepts)
**Option 1: Rogue-like Explorer**
- Choose a "Seed MIDI" as starter.
- Explore procedural dungeons generated from song structures.
- Find MIDI power-ups (drum loops, basslines).
- Final Boss: A massive symphony.

**Option 2: Studio Tycoon / Creature Breeder**
- Run a "Digital Creature Studio".
- Clients bring MIDIs for analysis/training.
- Breed hit-making creatures to top the charts.

**Option 3: Narrative Adventure**
- A corrupted MIDI file is destroying the digital world.
- Journey through Genre Realms (Classical, Jazz, Electronic).
- Recruit creatures to restore harmony.

## 🎨 Visuals & Aesthetics
*Visuals are 80% of the fun.*
- **Procedural Generation:** Use genome as seed for pixel-art or vector creatures.
    - **Limbs** ≈ Track count.
    - **Spikiness** ≈ Dissonance.
    - **Color Palette** ≈ Key/Chord palette.
- **Type Silhouettes:**
    - **Percussive:** Bulky/Spiky.
    - **Ambient:** Floaty/Tentacorporeal.
- **Evolution:** Visual metamorphosis (smoother than Pokémon).
- **Shiny Variants:** Extreme parameter outliers or perfect mathematical properties (e.g., Golden Ratio phrase lengths).

## ⚔️ Advanced Combat: Musical Battle System
Instead of just numbers, battles feel like a DJ duel.
- **Attacking:** Temporarily imposing your rhythm/tempo on the opponent (forces quantization).
- **Defending:** High harmonic complexity = resistance to key changes.
- **Absorb Move:** Literally adds a track from the defeated creature into your MIDI.
- **Victory:** Outputs a new MIDI file that is a mashup/remix of the two.

## 🌍 World & Metagame

### Rarity System
Explicit rarity tiers based on statistical outliers in the Lakh dataset:
- **Common:** Generic 4/4 pop in C major.
- **Uncommon:** Odd time signatures, microtonal elements.
- **Rare:** Extreme polyphony, extreme tempo, unusual instruments.
- **Legendary:** "Black MIDI" monsters, Conlon Nancarrow-level complexity.
- **Fossils:** Corrupted/broken files that become zombified/glitch creatures.

### MIDI Archaeology / "Digital Paleontology"
- **Evolutionary Trees:** Map songs by melodic similarity.
- **Excavation:** Find rare specimens in the dataset.
- **Hall of Fame / Museum:** Web gallery of coolest/rarest creatures with playable MIDI, waveform visualization, and 3D viewer.

### MIDI Terrain Generation
Procedural environments based on MIDI parameters:
- **Tempo** → Day/Night cycle speed.
- **Key** → Biome type.
- **Density** → Terrain complexity (Forest vs. Desert).
- **Velocity** → Weather intensity.

### Social & Economy
- **Scarcity:** "Hit Songs" are common/weak. Obscure MIDIs are rare/valuable.
- **Trading:** Players trade actual MIDI files to exchange creatures.
- **Producer's Journey:** Players act as producers, "mastering" creatures (training) and "remixing" them.
- **Viral Hooks:** "Turn your Spotify history into a team", "Upload your old band MIDIs".

## 🛠️ Technical Architecture

### Tech Stack
- **Core:** Python (mido, pretty_midi, music21, numpy, scipy, pandas)
- **ML/Analysis:** scikit-learn (Clustering/Classification)
- **Web/UI:** Flask, HTML/JS (Visualization)
- **Data:** Lakh MIDI Dataset (LMD)

### Data Structures
**Feature Vector Example:**
```python
midi_fingerprint = {
    "tempo": 128,
    "key_confidence": 0.87,
    "primary_instruments": [0, 48, 25],
    "melodic_complexity": 0.65,
    "rhythmic_entropy": 0.42,
    "genre_cluster": 3,
    "era_signature": 0.2
}
```

## 📅 Roadmap

### Phase 1: The Analyzer (Current Focus)
- [ ] Build `genome.py` to extract core features.
- [ ] Implement advanced features (Harmonic Stability, Syncopation).
- [ ] Create CLI tool to analyze single files.

### Phase 2: The Bestiary (Prototype)
- [ ] Process a subset (100 files) of Lakh dataset.
- [ ] Implement `taxonomy.py` to cluster files into Types.
- [ ] **Visuals:** Create procedural generation rules for creature sprites (Web UI).
- [ ] **Rarity:** Implement rarity tier logic based on statistical outliers.

### Phase 3: The Arena (Combat Alpha)
- [ ] Define Type Advantage logic in code.
- [ ] Implement "Musical Battle" logic (Tempo imposition, Track absorption).
- [ ] Add "Signature Moves" based on stats.

### Phase 4: The Laboratory (Breeding & Alchemy)
- [ ] Implement `mutation.py` for MIDI data manipulation.
- [ ] Create Breeding logic with name mashups and audio previews.

### Phase 5: The World (Lakh Integration)
- [ ] Batch process full Lakh dataset.
- [ ] Build "Search/Excavate" tools for the dataset.
- [ ] Implement "Hall of Fame" web gallery.
- [ ] Implement "Terrain" generation concepts.
