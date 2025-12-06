import unittest
from midimon.core.taxonomy import Taxonomist

class TestTaxonomy(unittest.TestCase):
    def setUp(self):
        self.taxonomist = Taxonomist()
        
        # Mock Genomes
        self.percussive_genome = {
            "instrument_families": {"Percussive": 0.8, "Bass": 0.2},
            "rhythmic_entropy": 0.9,
            "tempo": 140,
            "note_density": 10
        }
        
        self.ambient_genome = {
            "instrument_families": {"Synth Pad": 0.9},
            "rhythmic_entropy": 0.2,
            "tempo": 80,
            "note_density": 2
        }

    def test_classification(self):
        p_creature = self.taxonomist.classify(self.percussive_genome)
        self.assertEqual(p_creature['type'], "Percussive")
        
        a_creature = self.taxonomist.classify(self.ambient_genome)
        self.assertEqual(a_creature['type'], "Ambient")

    def test_stats(self):
        creature = self.taxonomist.classify(self.percussive_genome)
        stats = creature['stats']
        
        self.assertGreater(stats['Speed'], 100) # Should be fast
        self.assertGreater(stats['Attack'], 50)
        
        print("\nPercussive Stats:", stats)

if __name__ == '__main__':
    unittest.main()
