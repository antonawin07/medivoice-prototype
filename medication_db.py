import os
import sqlite3
from contextlib import closing
from datetime import datetime
from typing import Dict, List


class MedicationDB:
    def __init__(self, db_path: str = "meds.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        self._initialize_db()

    def _initialize_db(self):
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    preferred_lang TEXT DEFAULT 'hi',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            cursor.execute(
                "INSERT OR IGNORE INTO users (id, name, preferred_lang) VALUES (?, ?, ?)",
                (1, "Mr. Sharma", "hi"),
            )
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS medications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    name TEXT NOT NULL,
                    dosage TEXT,
                    schedule_time TIME,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS dose_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    medication_id INTEGER,
                    taken_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    confidence_score FLOAT,
                    status TEXT DEFAULT 'logged',
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (medication_id) REFERENCES medications(id)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS refill_orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    medication_name TEXT,
                    quantity INTEGER DEFAULT 1,
                    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'pending',
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')

    def log_dose(self, user_id: int, med_name: str, confidence: float) -> Dict:
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM medications WHERE user_id=? AND name=?",
                (user_id, med_name),
            )
            result = cursor.fetchone()

            if result:
                med_id = result[0]
            else:
                cursor.execute(
                    "INSERT INTO medications (user_id, name) VALUES (?, ?)",
                    (user_id, med_name),
                )
                med_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO dose_logs
                    (user_id, medication_id, confidence_score)
                VALUES (?, ?, ?)
                """,
                (user_id, med_id, confidence),
            )

        return {
            "status": "logged",
            "medication": med_name,
            "timestamp": datetime.now().strftime("%H:%M"),
            "confidence": confidence,
        }

    def create_refill_order(
        self, user_id: int, med_name: str, qty: int = 1
    ) -> Dict:
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO refill_orders
                    (user_id, medication_name, quantity)
                VALUES (?, ?, ?)
                """,
                (user_id, med_name, qty),
            )
            order_id = cursor.lastrowid

        return {
            "order_id": order_id,
            "medication": med_name,
            "quantity": qty,
            "status": "pending",
        }

    def get_user_history(self, user_id: int, limit: int = 10) -> List[Dict]:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT d.taken_at, m.name, d.confidence_score, d.status
                FROM dose_logs d
                JOIN medications m ON d.medication_id = m.id
                WHERE d.user_id = ?
                ORDER BY d.taken_at DESC
                LIMIT ?
                """,
                (user_id, limit),
            )
            return [dict(row) for row in cursor.fetchall()]
