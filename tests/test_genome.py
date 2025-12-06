import unittest
import os
import pretty_midi
from midimon.core.genome import MidiGenome

class TestMidiGenome(unittest.TestCase):
    def setUp(self):
        self.test_file = "test_creature.mid"
        self._create_dummy_midi()

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def _create_dummy_midi(self):
        """Creates a simple MIDI file for testing."""
        pm = pretty_midi.PrettyMIDI()
        inst = pretty_midi.Instrument(program=0) # Piano
        # Add some notes
        note1 = pretty_midi.Note(velocity=100, pitch=60, start=0, end=0.5)
        note2 = pretty_midi.Note(velocity=80, pitch=64, start=0.5, end=1.0)
        note3 = pretty_midi.Note(velocity=90, pitch=67, start=1.0, end=1.5)
        inst.notes.extend([note1, note2, note3])
        pm.instruments.append(inst)
        pm.write(self.test_file)

    def test_analyze(self):
        genome = MidiGenome(self.test_file)
        features = genome.analyze()
        
        self.assertIsNotNone(features)
        self.assertEqual(features['filename'], self.test_file)
        self.assertGreater(features['duration'], 0)
        self.assertGreater(features['note_density'], 0)
        self.assertEqual(features['instrument_palette'], [0])
        self.assertIn('Piano', features['instrument_families'])
        self.assertAlmostEqual(features['instrument_families']['Piano'], 1.0)
        print("\nExtracted Features:", features)

if __name__ == '__main__':
    unittest.main()
