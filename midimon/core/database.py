import sqlite3
import json
import os
from datetime import datetime

class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Creatures table
        c.execute('''
            CREATE TABLE IF NOT EXISTS creatures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT,
                type TEXT,
                stats TEXT,
                visuals TEXT,
                genome TEXT,
                midi_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def add_creature(self, creature_data):
        conn = self.get_connection()
        c = conn.cursor()
        
        try:
            c.execute('''
                INSERT INTO creatures (filename, type, stats, visuals, genome, midi_path)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                creature_data['genome']['filename'],
                creature_data['type'],
                json.dumps(creature_data['stats']),
                json.dumps(creature_data['visuals']),
                json.dumps(creature_data['genome']),
                creature_data.get('midi_path', '')
            ))
            conn.commit()
            return c.lastrowid
        except Exception as e:
            print(f"DB Error: {e}")
            return None
        finally:
            conn.close()

    def get_all_creatures(self):
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        creatures = []
        try:
            c.execute('SELECT * FROM creatures ORDER BY created_at DESC')
            rows = c.fetchall()
            
            for row in rows:
                creatures.append({
                    'id': row['id'],
                    'type': row['type'],
                    'stats': json.loads(row['stats']),
                    'visuals': json.loads(row['visuals']),
                    'genome': json.loads(row['genome']),
                    'midi_path': row['midi_path']
                })
        finally:
            conn.close()
            
        return creatures

    def remove_creature(self, creature_id):
        conn = self.get_connection()
        c = conn.cursor()
        try:
            # Get midi path first to delete file if needed
            c.execute('SELECT midi_path FROM creatures WHERE id = ?', (creature_id,))
            row = c.fetchone()
            if row and row[0] and os.path.exists(row[0]):
                try:
                    os.remove(row[0])
                except:
                    pass # File might be gone already

            c.execute('DELETE FROM creatures WHERE id = ?', (creature_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"DB Error: {e}")
            return False
        finally:
            conn.close()
