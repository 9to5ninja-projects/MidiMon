import random

class BattleArena:
    TYPE_CHART = {
        "Percussive": {"strong": ["Harmonic"], "weak": ["Ambient"]},
        "Harmonic":   {"strong": ["Melodic"],  "weak": ["Percussive"]},
        "Melodic":    {"strong": ["Ambient"],  "weak": ["Harmonic"]},
        "Ambient":    {"strong": ["Percussive"],"weak": ["Melodic"]},
        "Dissonant":  {"strong": ["Symphonic"], "weak": ["Harmonic"]}, 
        "Symphonic":  {"strong": ["Dissonant"], "weak": ["Dissonant"]},
        "Glitch":     {"strong": ["Symphonic", "Harmonic"], "weak": ["Glitch"]} # Strong vs Order, Weak vs Chaos
    }

    def __init__(self):
        pass

    def fight(self, fighter1, fighter2):
        """
        Simulates a battle between two creatures.
        Returns a tuple (log, winner_name).
        """
        f1 = fighter1.copy()
        f2 = fighter2.copy()
        
        # Initialize battle state
        f1['current_hp'] = f1['stats']['HP']
        f2['current_hp'] = f2['stats']['HP']
        f1['max_hp'] = f1['stats']['HP']
        f2['max_hp'] = f2['stats']['HP']
        
        f1_name = f1['genome']['filename']
        f2_name = f2['genome']['filename']
        
        log = []
        log.append({"message": f"Battle start: {f1_name} ({f1['type']}) vs {f2_name} ({f2['type']})", "type": "info"})
        
        turn = 1
        while f1['current_hp'] > 0 and f2['current_hp'] > 0:
            # Determine turn order based on Speed
            # Add some randomness to speed
            s1 = f1['stats']['Speed'] * random.uniform(0.9, 1.1)
            s2 = f2['stats']['Speed'] * random.uniform(0.9, 1.1)
            
            first, second = (f1, f2) if s1 > s2 else (f2, f1)
            first_name = first['genome']['filename']
            second_name = second['genome']['filename']
            
            # First attacks Second
            damage, eff_msg = self.calculate_damage(first, second)
            
            # Glitch Self-Damage Check
            if first['type'] == 'Glitch' and random.random() < 0.2:
                recoil = int(damage * 0.5)
                first['current_hp'] -= recoil
                log.append({
                    "message": f"{first_name} glitches out and takes {recoil} recoil damage!",
                    "type": "damage",
                    "attacker": first_name,
                    "damage": recoil,
                    "effectiveness": "(Recoil)",
                    "f1_hp": f1['current_hp'],
                    "f2_hp": f2['current_hp'],
                    "f1_max": f1['max_hp'],
                    "f2_max": f2['max_hp']
                })
                if first['current_hp'] <= 0: break

            second['current_hp'] -= damage
            log.append({
                "message": f"{first_name} attacks for {damage} damage! {eff_msg}", 
                "type": "damage",
                "attacker": first_name,
                "damage": damage,
                "effectiveness": eff_msg,
                "f1_hp": f1['current_hp'],
                "f2_hp": f2['current_hp'],
                "f1_max": f1['max_hp'],
                "f2_max": f2['max_hp']
            })
            
            if second['current_hp'] <= 0:
                break
                
            # Second attacks First
            damage, eff_msg = self.calculate_damage(second, first)

            # Glitch Self-Damage Check
            if second['type'] == 'Glitch' and random.random() < 0.2:
                recoil = int(damage * 0.5)
                second['current_hp'] -= recoil
                log.append({
                    "message": f"{second_name} glitches out and takes {recoil} recoil damage!",
                    "type": "damage",
                    "attacker": second_name,
                    "damage": recoil,
                    "effectiveness": "(Recoil)",
                    "f1_hp": f1['current_hp'],
                    "f2_hp": f2['current_hp'],
                    "f1_max": f1['max_hp'],
                    "f2_max": f2['max_hp']
                })
                if second['current_hp'] <= 0: break

            first['current_hp'] -= damage
            log.append({
                "message": f"{second_name} attacks for {damage} damage! {eff_msg}", 
                "type": "damage",
                "attacker": second_name,
                "damage": damage,
                "effectiveness": eff_msg,
                "f1_hp": f1['current_hp'],
                "f2_hp": f2['current_hp'],
                "f1_max": f1['max_hp'],
                "f2_max": f2['max_hp']
            })
            
            turn += 1
            if turn > 50: # Prevent infinite loops
                log.append({"message": "Battle timed out!", "type": "info"})
                break
                
        winner = f1_name if f1['current_hp'] > 0 else f2_name
        return log, winner

    def calculate_damage(self, attacker, defender):
        # Damage formula: (Attack / Defense) * Power * Random
        # We don't have moves yet, so use a base power
        power = 50
        
        # Use Sp. Atk vs Sp. Def if the creature is "Melodic" or "Harmonic" (Magic users?)
        # Or just mix them. Let's keep it simple.
        # If Attack > Sp. Atk, use Physical.
        
        if attacker['stats']['Attack'] > attacker['stats']['Sp. Atk']:
            atk = attacker['stats']['Attack']
            defn = defender['stats']['Defense']
        else:
            atk = attacker['stats']['Sp. Atk']
            defn = defender['stats']['Sp. Def']
            
        # Avoid division by zero
        if defn == 0: defn = 1
        
        damage = (atk / defn) * power * random.uniform(0.85, 1.0)
        
        # Type effectiveness
        atk_type = attacker.get('type', 'Unknown')
        def_type = defender.get('type', 'Unknown')
        
        multiplier = 1.0
        eff_msg = ""
        
        type_data = self.TYPE_CHART.get(atk_type)
        if type_data:
            if def_type in type_data.get("strong", []):
                multiplier = 2.0
                eff_msg = "(Super Effective!)"
            elif def_type in type_data.get("weak", []):
                multiplier = 0.5
                eff_msg = "(Not very effective...)"
        
        damage = int(max(1, damage * multiplier))
        
        return damage, eff_msg
