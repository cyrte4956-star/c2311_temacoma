import sqlite3
import json

from config import DB_PATH, DEFAULT_VIRTUAL_CHARGE


class Database:

    def __init__(self):
        self.connection = sqlite3.connect(DB_PATH)
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.create_tables()

    def create_tables(self):

        cursor = self.connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY,
                left_clicks INTEGER DEFAULT 0,
                right_clicks INTEGER DEFAULT 0,
                middle_clicks INTEGER DEFAULT 0,
                keyboard_presses INTEGER DEFAULT 0
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                name TEXT PRIMARY KEY,
                value TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS virtual_devices (
                name TEXT PRIMARY KEY,
                charge REAL
            )
        """)

        cursor.execute("""
            INSERT OR IGNORE INTO statistics
            (id, left_clicks, right_clicks,
             middle_clicks, keyboard_presses)
            VALUES (1, 0, 0, 0, 0)
        """)

        cursor.execute("""
            INSERT OR IGNORE INTO virtual_devices
            (name, charge)
            VALUES ('mouse', ?)
        """, (DEFAULT_VIRTUAL_CHARGE,))

        cursor.execute("""
            INSERT OR IGNORE INTO virtual_devices
            (name, charge)
            VALUES ('keyboard', ?)
        """, (DEFAULT_VIRTUAL_CHARGE,))

        self.connection.commit()

    def get_statistics(self):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT left_clicks, right_clicks,
                   middle_clicks, keyboard_presses
            FROM statistics
            WHERE id = 1
        """)

        result = cursor.fetchone()

        return {
            "left": result[0],
            "right": result[1],
            "middle": result[2],
            "keyboard": result[3],
            "total_clicks": sum(result[:3])
        }

    def add_event(self, event_type):

        columns = {
            "left": "left_clicks",
            "right": "right_clicks",
            "middle": "middle_clicks",
            "keyboard": "keyboard_presses"
        }

        column = columns.get(event_type)

        if not column:
            return

        self.connection.execute(
            f"UPDATE statistics SET {column} = {column} + 1 WHERE id = 1"
        )

        self.connection.commit()

    def get_virtual_charge(self, name):

        cursor = self.connection.cursor()

        cursor.execute(
            "SELECT charge FROM virtual_devices WHERE name = ?",
            (name,)
        )

        result = cursor.fetchone()

        return result[0] if result else 100.0

    def set_virtual_charge(self, name, charge):

        charge = max(0.0, min(100.0, charge))

        self.connection.execute("""
            INSERT OR REPLACE INTO virtual_devices
            (name, charge)
            VALUES (?, ?)
        """, (name, charge))

        self.connection.commit()

    def get_setting(self, name, default=None):

        cursor = self.connection.cursor()

        cursor.execute(
            "SELECT value FROM settings WHERE name = ?",
            (name,)
        )

        result = cursor.fetchone()

        if result is None:
            return default

        try:
            return json.loads(result[0])
        except (ValueError, TypeError):
            return default

    def set_setting(self, name, value):

        self.connection.execute("""
            INSERT OR REPLACE INTO settings (name, value)
            VALUES (?, ?)
        """, (name, json.dumps(value)))

        self.connection.commit()

    def reset_statistics(self):

        self.connection.execute("""
            UPDATE statistics
            SET left_clicks = 0,
                right_clicks = 0,
                middle_clicks = 0,
                keyboard_presses = 0
            WHERE id = 1
        """)

        self.connection.commit()

    def reset_virtual_charge(self):

        self.set_virtual_charge("mouse", 100.0)
        self.set_virtual_charge("keyboard", 100.0)

    def close(self):
        self.connection.close()