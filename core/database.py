import sqlite3

from utils.decorators import log_execution

class ScoreRepository:
    def __init__(self, db_path="scores.db"):
        self.db_path = db_path
        self._init_db()

    @log_execution
    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_name TEXT,
                    score INTEGER,
                    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()

    @log_execution
    def save_score(self, player_name, score):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('INSERT INTO scores (player_name, score) VALUES (?, ?)', (player_name, score))
            conn.commit()

    def get_top_scores(self, limit=5):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT player_name, score FROM scores ORDER BY score DESC LIMIT ?', (limit,))
            return cursor.fetchall()
