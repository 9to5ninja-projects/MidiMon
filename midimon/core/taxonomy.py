from typing import Dict, Any, List
from midimon.core.constants import CREATURE_TYPES

class Taxonomist:
    """
    Classifies MIDI genomes into Creature Types and calculates base stats.
    """

    def classify(self, genome: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determines the creature type and stats based on the genome.
        """
        creature_type = self._determine_type(genome)
        stats = self._calculate_stats(genome, creature_type)
        
        return {
            "type": creature_type,
            "stats": stats,
            "genome": genome # Keep reference to original genome
        }

    def _determine_type(self, genome: Dict[str, Any]) -> str:
        """
        Determines the creature type based on instrument families and musical features.
        """
        families = genome.get("instrument_families", {})
        rhythmic_entropy = genome.get("rhythmic_entropy", 0)
        melodic_complexity = genome.get("melodic_complexity", 0)
        note_density = genome.get("note_density", 0)
        
        # 1. Percussive (Fire)
        # High percentage of percussive instruments OR very high rhythmic entropy
        percussive_score = families.get("Percussive", 0) + families.get("Chromatic Percussion", 0)
        if percussive_score > 0.4 or rhythmic_entropy > 0.8:
            return "Percussive"

        # 2. Symphonic (Dragon/Light)
        # High number of instrument families used (Ensemble, Strings, Brass)
        orchestral_score = families.get("Strings", 0) + families.get("Brass", 0) + families.get("Ensemble", 0) + families.get("Reed", 0)
        if orchestral_score > 0.5:
            return "Symphonic"

        # 3. Ambient (Grass)
        # Low note density, presence of Pads/Synth Effects
        ambient_score = families.get("Synth Pad", 0) + families.get("Synth Effects", 0)
        if ambient_score > 0.3 or (note_density < 3.0 and "Piano" not in families):
            return "Ambient"

        # 4. Melodic (Electric)
        # High melodic complexity, Lead instruments
        lead_score = families.get("Synth Lead", 0) + families.get("Guitar", 0)
        if lead_score > 0.3 or melodic_complexity > 0.6:
            return "Melodic"

        # 5. Dissonant (Dark)
        # High entropy but not percussive? Or maybe based on key confidence (if we had it)
        # For now, let's use a combination of high complexity and high entropy
        if melodic_complexity > 0.7 and rhythmic_entropy > 0.7:
            return "Dissonant"

        # 6. Harmonic (Water)
        # Default fallback, or high Piano/Organ/Pad usage without being Ambient
        return "Harmonic"

    def _calculate_stats(self, genome: Dict[str, Any], creature_type: str) -> Dict[str, int]:
        """
        Calculates base stats (0-255) based on genome features.
        """
        # Normalize features to 0-1 range roughly
        tempo = min(genome.get("tempo", 120) / 200.0, 1.0)
        density = min(genome.get("note_density", 5) / 20.0, 1.0)
        complexity = genome.get("melodic_complexity", 0.5)
        entropy = genome.get("rhythmic_entropy", 0.5)
        dynamics = min(genome.get("dynamics_range", 20) / 40.0, 1.0)
        duration = min(genome.get("duration", 180) / 300.0, 1.0)

        # Base Stats Calculation
        hp = int((density * 0.5 + duration * 0.5) * 255)
        attack = int((dynamics * 0.6 + density * 0.4) * 255)
        defense = int((1.0 - entropy) * 255) # Low entropy = stable structure = high defense
        speed = int(tempo * 255)
        sp_atk = int(complexity * 255)
        sp_def = int(entropy * 255) # High entropy = hard to hit/predict

        # Type Bonuses
        if creature_type == "Percussive":
            attack = min(int(attack * 1.2), 255)
            speed = min(int(speed * 1.1), 255)
        elif creature_type == "Harmonic":
            defense = min(int(defense * 1.2), 255)
            hp = min(int(hp * 1.1), 255)
        elif creature_type == "Melodic":
            sp_atk = min(int(sp_atk * 1.3), 255)
            speed = min(int(speed * 1.1), 255)
        elif creature_type == "Ambient":
            hp = min(int(hp * 1.4), 255)
            speed = int(speed * 0.8)
        elif creature_type == "Symphonic":
            # Balanced boost
            hp = min(int(hp * 1.1), 255)
            attack = min(int(attack * 1.1), 255)
            defense = min(int(defense * 1.1), 255)
            sp_atk = min(int(sp_atk * 1.1), 255)
            sp_def = min(int(sp_def * 1.1), 255)
        elif creature_type == "Dissonant":
            attack = min(int(attack * 1.3), 255)
            defense = int(defense * 0.8)
            sp_atk = min(int(sp_atk * 1.2), 255)

        return {
            "HP": max(10, hp),
            "Attack": max(10, attack),
            "Defense": max(10, defense),
            "Speed": max(10, speed),
            "Sp. Atk": max(10, sp_atk),
            "Sp. Def": max(10, sp_def)
        }
