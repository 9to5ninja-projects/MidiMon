from typing import Dict, Any

class Visualizer:
    """
    Generates visual traits for MidiMon creatures based on their genome and type.
    """

    KEY_COLORS = {
        "C": "#4CAF50",  # Green (Nature)
        "G": "#2196F3",  # Blue (Water)
        "D": "#FFEB3B",  # Yellow (Electric)
        "A": "#FF9800",  # Orange (Fire)
        "E": "#F44336",  # Red (Aggressive)
        "B": "#9C27B0",  # Purple (Poison)
        "F#": "#212121", # Black (Dark/Rock)
        "Gb": "#212121",
        "C#": "#795548", # Brown (Ground)
        "Db": "#E91E63", # Pink (Fairy)
        "Ab": "#00BCD4", # Cyan (Ice)
        "Eb": "#009688", # Teal
        "Bb": "#607D8B", # Blue Grey (Steel)
        "F": "#FFFFFF",  # White (Air)
    }

    TYPE_SHAPES = {
        "Percussive": "Spiky",
        "Harmonic": "Geometric",
        "Melodic": "Streamlined",
        "Ambient": "Amorphous",
        "Dissonant": "Jagged",
        "Symphonic": "Complex",
        "Glitch": "Glitchy"
    }

    def generate_traits(self, genome: Dict[str, Any], creature_type: str) -> Dict[str, Any]:
        """
        Generates a dictionary of visual traits.
        """
        return {
            "color": self._get_color(genome),
            "shape": self.TYPE_SHAPES.get(creature_type, "Blob"),
            "size": self._get_size(genome),
            "limbs": self._get_limb_count(genome),
            "aura": self._get_aura(genome),
            "eyes": self._get_eye_count(genome)
        }

    def _get_color(self, genome: Dict[str, Any]) -> str:
        """Determines color based on Key Signature."""
        key_sig = genome.get("key_signature", "C Major")
        # Extract root note (e.g., "C" from "C Major" or "F#" from "F# minor")
        root = key_sig.split()[0] if key_sig else "C"
        
        base_color = self.KEY_COLORS.get(root, "#9E9E9E") # Default Grey
        
        # Darken for minor keys (simple heuristic string check)
        if "minor" in key_sig.lower():
            # In a real app, we'd do proper HSL manipulation
            return f"Dark {base_color}" 
        return base_color

    def _get_size(self, genome: Dict[str, Any]) -> float:
        """Size based on Note Density and Duration."""
        density = genome.get("note_density", 5)
        duration = genome.get("duration", 180)
        # Normalize to a scale of 0.5 to 3.0
        size_score = (density / 20.0) + (duration / 600.0)
        return round(max(0.5, min(size_score, 3.0)), 2)

    def _get_limb_count(self, genome: Dict[str, Any]) -> int:
        """Limbs based on number of instrument families or tracks."""
        families = genome.get("instrument_families", {})
        return max(2, len(families) * 2)

    def _get_aura(self, genome: Dict[str, Any]) -> str:
        """Aura based on Rhythmic Entropy."""
        entropy = genome.get("rhythmic_entropy", 0)
        if entropy > 0.8:
            return "Chaotic Glitch"
        elif entropy > 0.5:
            return "Pulsing"
        else:
            return "Steady Glow"

    def _get_eye_count(self, genome: Dict[str, Any]) -> int:
        """Eyes based on Melodic Complexity."""
        complexity = genome.get("melodic_complexity", 0)
        if complexity > 0.8:
            return 5 # Many eyes for high intelligence
        elif complexity > 0.5:
            return 3
        elif complexity < 0.2:
            return 1 # Cyclops for simple melodies
        return 2
