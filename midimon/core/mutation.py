import pretty_midi
import random
import os
import copy

class MutationEngine:
    """
    Handles MIDI mutation and breeding logic.
    """

    def mutate(self, input_path: str, output_path: str, intensity: float = 0.1) -> bool:
        """
        Applies random mutations to a MIDI file.
        intensity: 0.0 to 1.0 (higher = more drastic changes)
        """
        try:
            pm = pretty_midi.PrettyMIDI(input_path)
            
            # 1. Tempo Mutation
            if random.random() < intensity:
                self._mutate_tempo(pm, intensity)

            # 2. Instrument Mutation
            if random.random() < intensity:
                self._mutate_instruments(pm, intensity)

            # 3. Pitch Mutation (Transposition)
            if random.random() < intensity:
                self._mutate_pitch(pm, intensity)

            # 4. Rhythm Mutation (Jitter)
            if random.random() < intensity:
                self._mutate_rhythm(pm, intensity)

            pm.write(output_path)
            return True
        except Exception as e:
            print(f"Mutation failed: {e}")
            return False

    def breed(self, parent1_path: str, parent2_path: str, output_path: str) -> bool:
        """
        Combines two MIDI files to create an offspring.
        """
        try:
            p1 = pretty_midi.PrettyMIDI(parent1_path)
            p2 = pretty_midi.PrettyMIDI(parent2_path)
            
            child = pretty_midi.PrettyMIDI()
            
            # Inherit Tempo (Average)
            # pretty_midi doesn't have a simple set_tempo, it uses tempo_change events
            # We'll just estimate and set one initial tempo
            try:
                tempo1 = p1.estimate_tempo()
            except:
                tempo1 = 120.0
                
            try:
                tempo2 = p2.estimate_tempo()
            except:
                tempo2 = 120.0
                
            avg_tempo = (tempo1 + tempo2) / 2
            # Clear existing tempo changes and add new one? 
            # pretty_midi writes tempo based on the object structure, but it's a bit complex.
            # Easier to just let it inherit tracks and their timing, but scaling time is hard.
            # For MVP, we will just copy tracks.
            
            # Track Splicing
            # Take half tracks from P1, half from P2
            tracks1 = p1.instruments
            tracks2 = p2.instruments
            
            # Shuffle and pick
            random.shuffle(tracks1)
            random.shuffle(tracks2)
            
            # Take top 50% from each
            n1 = max(1, len(tracks1) // 2)
            n2 = max(1, len(tracks2) // 2)
            
            child_tracks = tracks1[:n1] + tracks2[:n2]
            
            # Add to child
            # Note: We need to deepcopy to avoid issues if we modify them later
            for track in child_tracks:
                child.instruments.append(copy.deepcopy(track))
            
            child.write(output_path)
            return True
        except Exception as e:
            print(f"Breeding failed: {e}")
            return False

    def _mutate_tempo(self, pm: pretty_midi.PrettyMIDI, intensity: float):
        """Scales the timing of all notes to change tempo."""
        # This is tricky in pretty_midi post-load. 
        # A simpler hack is to just modify the tempo change events if they exist.
        # Or we can't easily change it without rewriting all note start/ends.
        # Let's skip complex time scaling for MVP and just try to modify the first tempo change.
        # Note: pretty_midi.write() uses the tick scale.
        pass 

    def _mutate_instruments(self, pm: pretty_midi.PrettyMIDI, intensity: float):
        """Randomly swaps instruments."""
        for inst in pm.instruments:
            if not inst.is_drum and random.random() < intensity:
                # Shift program by small amount or random?
                # Let's stay within family if intensity is low, random if high
                if intensity < 0.5:
                    change = random.randint(-5, 5)
                    inst.program = max(0, min(127, inst.program + change))
                else:
                    inst.program = random.randint(0, 127)

    def _mutate_pitch(self, pm: pretty_midi.PrettyMIDI, intensity: float):
        """Transposes notes."""
        semitones = random.randint(-3, 3)
        if intensity > 0.7:
            semitones = random.randint(-12, 12)
            
        for inst in pm.instruments:
            if not inst.is_drum:
                for note in inst.notes:
                    note.pitch = max(0, min(127, note.pitch + semitones))

    def _mutate_rhythm(self, pm: pretty_midi.PrettyMIDI, intensity: float):
        """Adds jitter to note start times."""
        jitter_amount = 0.05 * intensity # up to 50ms jitter
        for inst in pm.instruments:
            for note in inst.notes:
                shift = random.uniform(-jitter_amount, jitter_amount)
                note.start = max(0, note.start + shift)
                note.end = max(note.start + 0.01, note.end + shift)
