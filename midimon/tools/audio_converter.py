import librosa
import numpy as np
import pretty_midi
import os
import warnings

# Suppress warnings
warnings.filterwarnings("ignore")

class AudioToMidiConverter:
    def __init__(self, max_duration=60.0):
        self.max_duration = max_duration

    def convert(self, audio_path, output_midi_path):
        """
        Converts an audio file to MIDI using pitch tracking and onset detection.
        """
        try:
            # 1. Load Audio
            # Load only up to max_duration to prevent gaming/long processing
            y, sr = librosa.load(audio_path, sr=None, duration=self.max_duration)
            
            # 2. Pitch Detection (Melody)
            # fmin=Note C2, fmax=Note C7
            f0, voiced_flag, voiced_probs = librosa.pyin(y, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C7'), sr=sr)
            
            # 3. Onset Detection (Rhythm)
            onset_env = librosa.onset.onset_strength(y=y, sr=sr)
            onsets = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, units='time')
            
            # Calculate Voicing Ratio (Melodic vs Percussive source)
            # voiced_flag is boolean array
            voicing_ratio = np.sum(voiced_flag) / len(voiced_flag)
            
            # 4. Create MIDI
            pm = pretty_midi.PrettyMIDI()
            
            # -- Melody Tracks (Split by range for diversity) --
            # Bass (< C3 / 48), Mid (C3-C5), High (> C5 / 72)
            bass_inst = pretty_midi.Instrument(program=32, name="Bass") # Acoustic Bass
            piano_inst = pretty_midi.Instrument(program=0, name="Piano") # Acoustic Grand
            flute_inst = pretty_midi.Instrument(program=73, name="Flute") # Flute
            
            # Convert f0 to midi notes
            # This is a naive frame-to-note conversion. 
            # We need to group consecutive frames with similar pitch.
            times = librosa.times_like(f0, sr=sr)
            
            current_note = None
            min_note_duration = 0.1 # seconds
            
            for i, (freq, is_voiced) in enumerate(zip(f0, voiced_flag)):
                if is_voiced and not np.isnan(freq):
                    midi_pitch = int(round(librosa.hz_to_midi(freq)))
                    time = times[i]
                    
                    # Determine target instrument based on pitch
                    if midi_pitch < 48:
                        target_inst = bass_inst
                    elif midi_pitch > 72:
                        target_inst = flute_inst
                    else:
                        target_inst = piano_inst

                    # If we have a current note, check if we should continue it
                    if current_note is not None:
                        # Check if pitch is same AND instrument is same (implied by pitch range)
                        # Actually, if pitch changes range, we must stop the note.
                        
                        # Simple logic: If pitch changes > 1 semitone, stop.
                        if abs(current_note.pitch - midi_pitch) <= 1:
                            current_note.end = time
                        else:
                            # End previous note
                            if current_note.end - current_note.start >= min_note_duration:
                                # Add to correct instrument
                                if current_note.pitch < 48:
                                    bass_inst.notes.append(current_note)
                                elif current_note.pitch > 72:
                                    flute_inst.notes.append(current_note)
                                else:
                                    piano_inst.notes.append(current_note)
                            
                            # Start new note
                            current_note = pretty_midi.Note(velocity=100, pitch=midi_pitch, start=time, end=time + 0.01)
                    else:
                        # Start new note
                        current_note = pretty_midi.Note(velocity=100, pitch=midi_pitch, start=time, end=time + 0.01)
                else:
                    # Silence
                    if current_note is not None:
                        if current_note.end - current_note.start >= min_note_duration:
                            if current_note.pitch < 48:
                                bass_inst.notes.append(current_note)
                            elif current_note.pitch > 72:
                                flute_inst.notes.append(current_note)
                            else:
                                piano_inst.notes.append(current_note)
                        current_note = None
                        
            # Flush last note
            if current_note is not None and (current_note.end - current_note.start >= min_note_duration):
                if current_note.pitch < 48:
                    bass_inst.notes.append(current_note)
                elif current_note.pitch > 72:
                    flute_inst.notes.append(current_note)
                else:
                    piano_inst.notes.append(current_note)
                
            # Add instruments if they have notes
            if len(bass_inst.notes) > 0: pm.instruments.append(bass_inst)
            if len(piano_inst.notes) > 0: pm.instruments.append(piano_inst)
            if len(flute_inst.notes) > 0: pm.instruments.append(flute_inst)
            
            # -- Rhythm Track --
            # Add a drum hit at detected onsets
            # If the source is highly melodic (singing), we don't want to drown it in drums.
            # If it's percussive (beatboxing), we want all the drums.
            
            drum_inst = pretty_midi.Instrument(program=0, is_drum=True, name="Rhythm")
            
            # Filter onsets based on voicing
            if voicing_ratio > 0.3:
                # Melodic source: Only keep strongest onsets (e.g., beat drops)
                # We need the onset strength at the detected times
                onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, units='frames')
                onset_strengths = onset_env[onset_frames]
                
                if len(onset_strengths) > 0:
                    threshold = np.percentile(onset_strengths, 80) # Top 20% only
                    filtered_onsets = [t for t, s in zip(onsets, onset_strengths) if s >= threshold]
                    final_onsets = filtered_onsets
                else:
                    final_onsets = []
            else:
                # Percussive source: Keep all onsets
                final_onsets = onsets

            for onset_time in final_onsets:
                # Kick drum (36)
                note = pretty_midi.Note(velocity=80, pitch=36, start=onset_time, end=onset_time + 0.1)
                drum_inst.notes.append(note)
                
            if len(drum_inst.notes) > 0:
                pm.instruments.append(drum_inst)
            
            # Save
            pm.write(output_midi_path)
            return True
            
        except Exception as e:
            print(f"Conversion failed for {audio_path}: {e}")
            return False

if __name__ == "__main__":
    # Test
    pass
