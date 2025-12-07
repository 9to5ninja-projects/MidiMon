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
        
        # 0. Glitch (New - Artifacts/Chaos)
        # Extremely high density and complexity, likely from noise or bad conversion
        if note_density > 8.0 and melodic_complexity > 0.8:
            return "Glitch"

        # 1. Percussive (Fire)
        # High percentage of percussive instruments OR very high rhythmic entropy
        # Increased threshold to 0.6 to prevent hybrid tracks from always being Percussive
        percussive_score = families.get("Percussive", 0) + families.get("Chromatic Percussion", 0)
        if percussive_score > 0.6 or rhythmic_entropy > 0.85:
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
        # LOWERED THRESHOLD: 0.6 -> 0.45 for entropy, 0.6 for complexity
        # Based on stats: Entropy 90th percentile is 0.45, so this makes top 10% entropy + high complexity = Dissonant
        # FURTHER ADJUSTMENT: Lower complexity threshold to 0.5 to catch more "weird" files
        if melodic_complexity > 0.5 and rhythmic_entropy > 0.4:
            return "Dissonant"


        # 6. Harmonic (Water)
        # Default fallback, or high Piano/Organ/Pad usage without being Ambient
        return "Harmonic"

    def _calculate_stats(self, genome: Dict[str, Any], creature_type: str) -> Dict[str, int]:
        """
        Calculates base stats (0-255) based on genome features.
        """
        # Normalize features to 0-1 range roughly
        # Tempo: 120 BPM should be average (~0.5), 240 BPM max (1.0)
        # Previous: tempo / 200.0 -> 120/200 = 0.6. 200+ = 1.0.
        # New: Sigmoid-like or just wider range. Let's map 60-180 to 0.2-0.8
        raw_tempo = genome.get("tempo", 120)
        tempo = min(max((raw_tempo - 40) / 200.0, 0.1), 1.0) # 40bpm -> 0.0, 240bpm -> 1.0
        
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

        # Ensure minimum stats
        hp = max(10, hp)
        attack = max(10, attack)
        defense = max(10, defense)
        speed = max(10, speed)
        sp_atk = max(10, sp_atk)
        sp_def = max(10, sp_def)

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
        elif creature_type == "Glitch":
            # Glass Cannon: Extreme Attack/Sp.Atk, Low HP/Defense
            attack = min(int(attack * 1.5), 255)
            sp_atk = min(int(sp_atk * 1.5), 255)
            hp = int(hp * 0.5)
            defense = int(defense * 0.5)
            # Self-damage mechanic would be handled in BattleArena

        return {
            "HP": max(10, hp),
            "Attack": max(10, attack),
            "Defense": max(10, defense),
            "Speed": max(10, speed),
            "Sp. Atk": max(10, sp_atk),
            "Sp. Def": max(10, sp_def)
        }
