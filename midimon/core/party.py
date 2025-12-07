import json
import os
from typing import List, Dict, Any

class PartyManager:
    """
    Manages the user's collection of MidiMon creatures.
    Persists data to a JSON file.
    """
    def __init__(self, storage_path: str):
        self.storage_path = storage_path
        self._ensure_storage()

    def _ensure_storage(self):
        if not os.path.exists(self.storage_path):
            with open(self.storage_path, 'w') as f:
                json.dump([], f)

    def get_party(self) -> List[Dict[str, Any]]:
        """Returns the current party."""
        try:
            with open(self.storage_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def add_creature(self, creature: Dict[str, Any]) -> bool:
        """Adds a creature to the party."""
        party = self.get_party()
        
        # Check for duplicates (by filename for now, or generate a UUID later)
        # For now, let's allow duplicates but maybe tag them?
        # Actually, let's prevent exact duplicates to avoid spam
        for member in party:
            if member.get('genome', {}).get('filename') == creature.get('genome', {}).get('filename'):
                return False # Already exists
        
        party.append(creature)
        self._save_party(party)
        return True

    def remove_creature(self, index: int) -> bool:
        """Removes a creature by index."""
        party = self.get_party()
        if 0 <= index < len(party):
            party.pop(index)
            self._save_party(party)
            return True
        return False

    def _save_party(self, party: List[Dict[str, Any]]):
        with open(self.storage_path, 'w') as f:
            json.dump(party, f, indent=2)
