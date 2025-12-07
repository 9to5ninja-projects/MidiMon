
import sys
print("Testing imports...")
try:
    import librosa
    import numpy as np
    import pretty_midi
    print("Imports successful.")
except Exception as e:
    print(f"Import failed: {e}")
    sys.exit(1)

print("Testing librosa basic function...")
try:
    # Generate a dummy signal
    sr = 22050
    y = np.zeros(sr)
    # Test onset strength (signal processing)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    print("Librosa function successful.")
except Exception as e:
    print(f"Librosa function failed: {e}")
    sys.exit(1)
