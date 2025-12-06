"""
Constants and mappings for MidiMon analysis.
"""

# General MIDI Level 1 Instrument Families
INSTRUMENT_FAMILIES = {
    "Piano": range(0, 8),
    "Chromatic Percussion": range(8, 16),
    "Organ": range(16, 24),
    "Guitar": range(24, 32),
    "Bass": range(32, 40),
    "Strings": range(40, 48),
    "Ensemble": range(48, 56),
    "Brass": range(56, 64),
    "Reed": range(64, 72),
    "Pipe": range(72, 80),
    "Synth Lead": range(80, 88),
    "Synth Pad": range(88, 96),
    "Synth Effects": range(96, 104),
    "Ethnic": range(104, 112),
    "Percussive": range(112, 120),
    "Sound Effects": range(120, 128)
}

# Reverse mapping for quick lookup
PROGRAM_TO_FAMILY = {}
for family, r in INSTRUMENT_FAMILIES.items():
    for program in r:
        PROGRAM_TO_FAMILY[program] = family

# Creature Types (for Taxonomy)
CREATURE_TYPES = [
    "Percussive", # Fire
    "Harmonic",   # Water
    "Melodic",    # Electric
    "Ambient",    # Grass
    "Dissonant",  # Dark/Ghost
    "Symphonic"   # Dragon/Light
]
