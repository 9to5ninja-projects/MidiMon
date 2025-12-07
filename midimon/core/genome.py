import mido
import pretty_midi
import numpy as np
import music21
import warnings
from typing import Dict, List, Any, Optional
import os
from midimon.core.constants import PROGRAM_TO_FAMILY

# Suppress music21 warnings about lyrics and instruments
warnings.filterwarnings("ignore", module="music21.midi.translate")

class MidiGenome:
    """
    Extracts musical features from MIDI files to create a 'genome' for MidiMon creatures.
    """

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.filename = os.path.basename(file_path)
        self.pm = None
        self.mido_file = None
        self.features = {}

    def load(self) -> bool:
        """Loads the MIDI file using pretty_midi."""
        try:
            # Check file size
            if os.path.getsize(self.file_path) == 0:
                return False

            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                self.pm = pretty_midi.PrettyMIDI(self.file_path)
                # self.mido_file = mido.MidiFile(self.file_path) # Not used
            return True
        except Exception:
            # Fail silently, let the scanner handle the failure count
            return False

    def analyze(self) -> Dict[str, Any]:
        """Extracts all features and returns the genome dictionary."""
        if not self.pm:
            if not self.load():
                return {}

        self.features = {
            "filename": self.filename,
            "filepath": self.file_path, # Store absolute path for retrieval
            "duration": self.pm.get_end_time(),
            "tempo": self._get_tempo(),
            "key_signature": self._get_key_signature(),
            "time_signature": self._get_time_signature(),
            "note_density": self._get_note_density(),
            "instrument_palette": self._get_instrument_palette(),
            "instrument_families": self._get_instrument_families(),
            "melodic_complexity": self._get_melodic_complexity(),
            "rhythmic_entropy": self._get_rhythmic_entropy(),
            "dynamics_range": self._get_dynamics_range()
        }
        return self.features

    def _get_tempo(self) -> float:
        """Returns the estimated tempo in BPM."""
        return self.pm.estimate_tempo()

    def _get_key_signature(self) -> str:
        """Estimates the key signature using music21 for better accuracy."""
        try:
            # Convert pretty_midi object to a temporary MIDI file for music21
            # This is a bit inefficient but robust
            # Alternatively, we can just use the notes from pretty_midi to build a music21 stream
            
            # Let's try the simple metadata approach first
            if self.pm.key_signature_changes:
                k = self.pm.key_signature_changes[0]
                return pretty_midi.key_number_to_key_name(k.key_number)
            
            # Fallback to music21 analysis
            # We'll take a sample of notes to avoid processing huge files entirely
            score = music21.converter.parse(self.file_path)
            key = score.analyze('key')
            return f"{key.tonic.name} {key.mode}"
        except Exception as e:
            # print(f"Key estimation failed: {e}")
            return "C Major" # Default fallback

    def _get_time_signature(self) -> str:
        """Returns the most common time signature."""
        if self.pm.time_signature_changes:
            ts = self.pm.time_signature_changes[0]
            return f"{ts.numerator}/{ts.denominator}"
        return "4/4"

    def _get_note_density(self) -> float:
        """Calculates notes per second."""
        total_notes = sum(len(inst.notes) for inst in self.pm.instruments)
        duration = self.pm.get_end_time()
        return total_notes / duration if duration > 0 else 0

    def _get_instrument_palette(self) -> List[int]:
        """Returns a list of unique MIDI program numbers used."""
        programs = set()
        for inst in self.pm.instruments:
            if not inst.is_drum:
                programs.add(inst.program)
        return sorted(list(programs))

    def _get_instrument_families(self) -> Dict[str, float]:
        """Returns the distribution of instrument families (e.g., {'Piano': 0.5})."""
        total_notes = 0
        family_counts = {}

        for inst in self.pm.instruments:
            if inst.is_drum:
                family = "Percussive"
            else:
                family = PROGRAM_TO_FAMILY.get(inst.program, "Unknown")
            
            note_count = len(inst.notes)
            if note_count > 0:
                family_counts[family] = family_counts.get(family, 0) + note_count
                total_notes += note_count
        
        if total_notes == 0:
            return {}
            
        return {k: v / total_notes for k, v in family_counts.items()}

    def _get_melodic_complexity(self) -> float:
        """
        Estimates melodic complexity based on pitch variance and interval jumps.
        Returns a score between 0.0 and 1.0.
        """
        # This is a simplified heuristic
        all_pitches = []
        for inst in self.pm.instruments:
            if not inst.is_drum:
                for note in inst.notes:
                    all_pitches.append(note.pitch)
        
        if not all_pitches:
            return 0.0
            
        # Calculate standard deviation of pitches
        pitch_std = np.std(all_pitches)
        
        # Normalize (heuristic: std dev of 20 is very high)
        complexity = min(pitch_std / 20.0, 1.0)
        return float(complexity)

    def _get_rhythmic_entropy(self) -> float:
        """
        Estimates rhythmic entropy based on note onset times.
        Returns a score between 0.0 and 1.0.
        """
        onsets = self.pm.get_onsets()
        if len(onsets) < 2:
            return 0.0
            
        # Calculate inter-onset intervals (IOI)
        iois = np.diff(onsets)
        
        if len(iois) == 0:
            return 0.0

        # Use a histogram to approximate the probability distribution
        # We use counts instead of density to get probabilities
        hist, _ = np.histogram(iois, bins=20)
        
        # Normalize to get probabilities
        probs = hist / np.sum(hist)
        
        # Filter out zeros for log calculation
        probs = probs[probs > 0]
        
        if len(probs) == 0:
            return 0.0
            
        entropy = -np.sum(probs * np.log2(probs))
        
        # Normalize (max entropy for 20 bins is log2(20) ≈ 4.32)
        max_entropy = np.log2(20)
        normalized_entropy = min(entropy / max_entropy, 1.0)
        
        return float(normalized_entropy)

    def _get_dynamics_range(self) -> float:
        """Calculates the standard deviation of velocity."""
        velocities = []
        for inst in self.pm.instruments:
            for note in inst.notes:
                velocities.append(note.velocity)
        
        if not velocities:
            return 0.0
            
        return float(np.std(velocities))
