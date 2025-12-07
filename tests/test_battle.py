import unittest
from midimon.core.battle import BattleArena

class TestBattleArena(unittest.TestCase):
    def setUp(self):
        self.arena = BattleArena()
        self.fighter1 = {
            'genome': {'filename': 'f1.mid'},
            'stats': {
                'HP': 100,
                'Attack': 50,
                'Defense': 50,
                'Speed': 50,
                'Sp. Atk': 50,
                'Sp. Def': 50
            }
        }
        self.fighter2 = {
            'genome': {'filename': 'f2.mid'},
            'stats': {
                'HP': 100,
                'Attack': 50,
                'Defense': 50,
                'Speed': 50,
                'Sp. Atk': 50,
                'Sp. Def': 50
            }
        }

    def test_fight(self):
        log, winner = self.arena.fight(self.fighter1, self.fighter2)
        self.assertTrue(len(log) > 0)
        self.assertIn(winner, ['f1.mid', 'f2.mid'])
        
    def test_damage_calculation(self):
        # High attack vs Low defense
        self.fighter1['stats']['Attack'] = 100
        self.fighter2['stats']['Defense'] = 10
        damage = self.arena.calculate_damage(self.fighter1, self.fighter2)
        self.assertTrue(damage > 100) # Should be roughly (100/10)*50 = 500
        
        # Low attack vs High defense
        self.fighter1['stats']['Attack'] = 10
        self.fighter1['stats']['Sp. Atk'] = 5 # Ensure physical attack is used or SpAtk is also low
        self.fighter2['stats']['Defense'] = 100
        self.fighter2['stats']['Sp. Def'] = 100
        damage = self.arena.calculate_damage(self.fighter1, self.fighter2)
        self.assertTrue(damage < 10) # Should be roughly (10/100)*50 = 5

if __name__ == '__main__':
    unittest.main()
