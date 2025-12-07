import json
import os
from typing import List, Dict, Any
from midimon.core.database import Database

class PartyManager:
    """
    Manages the user's collection of MidiMon creatures.
    Persists data to a SQLite database.
    """
    def __init__(self, db_path: str):
        self.db = Database(db_path)

    def get_party(self) -> List[Dict[str, Any]]:
        """Returns the current party."""
        return self.db.get_all_creatures()

    def add_creature(self, creature: Dict[str, Any]) -> bool:
        """Adds a creature to the party."""
        # Check for duplicates (simple check by filename for now)
        party = self.get_party()
        for member in party:
            if member.get('genome', {}).get('filename') == creature.get('genome', {}).get('filename'):
                return False # Already exists
        
        return self.db.add_creature(creature) is not None

    def remove_creature(self, index: int) -> bool:
        """Removes a creature by index (mapped to ID)."""
        # The frontend sends an index, but DB uses ID.
        # We need to map index -> ID.
        party = self.get_party()
        if 0 <= index < len(party):
            creature_id = party[index]['id']
            return self.db.remove_creature(creature_id)
        return False


    def _save_party(self, party: List[Dict[str, Any]]):
        with open(self.storage_path, 'w') as f:
            json.dump(party, f, indent=2)
