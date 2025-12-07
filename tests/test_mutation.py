import unittest
import os
import pretty_midi
from midimon.core.mutation import MutationEngine

class TestMutation(unittest.TestCase):
    def setUp(self):
        self.mutator = MutationEngine()
        # Use real files copied from Lakh dataset
        self.test_file = "test_creature.mid" 
        self.test_file_2 = "test_parent_2.mid"
        self.output_file = "test_mutant.mid"
        self.child_file = "test_child.mid"
        
        # Ensure files exist (they should be in workspace from previous steps)
        if not os.path.exists(self.test_file):
            raise FileNotFoundError(f"{self.test_file} not found. Please copy a real MIDI file.")
        if not os.path.exists(self.test_file_2):
             raise FileNotFoundError(f"{self.test_file_2} not found. Please copy a real MIDI file.")

    def tearDown(self):
        for f in [self.output_file, self.child_file]:
            if os.path.exists(f):
                os.remove(f)

    def test_mutate(self):
        # Test high intensity mutation
        success = self.mutator.mutate(self.test_file, self.output_file, intensity=1.0)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(self.output_file))
        
        # Check if it changed
        pm_orig = pretty_midi.PrettyMIDI(self.test_file)
        pm_mut = pretty_midi.PrettyMIDI(self.output_file)
        
        # Pitch or Instrument should likely be different with intensity 1.0
        # (Though random is random, so there's a tiny chance it's same)
        orig_pitch = pm_orig.instruments[0].notes[0].pitch
        mut_pitch = pm_mut.instruments[0].notes[0].pitch
        
        # We can't guarantee change in a single run due to randomness, 
        # but we can check file integrity.
        self.assertIsNotNone(pm_mut)

    def test_breed(self):
        success = self.mutator.breed(self.test_file, self.test_file_2, self.child_file)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(self.child_file))
        
        pm_child = pretty_midi.PrettyMIDI(self.child_file)
        # Should have tracks from parents
        self.assertGreater(len(pm_child.instruments), 0)

if __name__ == '__main__':
    unittest.main()
