import unittest
from midimon.core.visuals import Visualizer

class TestVisuals(unittest.TestCase):
    def setUp(self):
        self.visualizer = Visualizer()
        self.genome = {
            "key_signature": "C Major",
            "note_density": 10,
            "duration": 120,
            "instrument_families": {"Piano": 0.5, "Drums": 0.5},
            "rhythmic_entropy": 0.9,
            "melodic_complexity": 0.1
        }
        self.creature_type = "Percussive"

    def test_generate_traits(self):
        traits = self.visualizer.generate_traits(self.genome, self.creature_type)
        
        self.assertEqual(traits['color'], "#4CAF50") # C Major = Green
        self.assertEqual(traits['shape'], "Spiky") # Percussive = Spiky
        self.assertEqual(traits['limbs'], 4) # 2 families * 2
        self.assertEqual(traits['aura'], "Chaotic Glitch") # High entropy
        self.assertEqual(traits['eyes'], 1) # Low complexity
        
        print("\nGenerated Visual Traits:", traits)

    def test_minor_key(self):
        genome = self.genome.copy()
        genome["key_signature"] = "A minor"
        traits = self.visualizer.generate_traits(genome, "Harmonic")
        self.assertTrue(traits['color'].startswith("Dark"))

if __name__ == '__main__':
    unittest.main()
