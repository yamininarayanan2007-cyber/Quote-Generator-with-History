from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import requests as req
import random

app = Flask(__name__)
CORS(app)

DB_PATH = "quotes.db"

FALLBACK_QUOTES = [
    {"content": "The only way to do great work is to love what you do.", "author": "Steve Jobs"},
    {"content": "In the middle of every difficulty lies opportunity.", "author": "Albert Einstein"},
    {"content": "It does not matter how slowly you go as long as you do not stop.", "author": "Confucius"},
    {"content": "Life is what happens when you're busy making other plans.", "author": "John Lennon"},
    {"content": "The future belongs to those who believe in the beauty of their dreams.", "author": "Eleanor Roosevelt"},
    {"content": "Success is not final, failure is not fatal: it is the courage to continue that counts.", "author": "Winston Churchill"},
    {"content": "Whether you think you can or you think you can't, you're right.", "author": "Henry Ford"},
    {"content": "The best time to plant a tree was 20 years ago. The second best time is now.", "author": "Chinese Proverb"},
]

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS quote_history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  content TEXT NOT NULL,
                  author TEXT,
                  fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def fetch_random_quote():
    try:
        res = req.get('https://api.quotable.io/random', timeout=4)
        if res.status_code == 200:
            data = res.json()
            return {"content": data["content"], "author": data["author"]}
    except Exception:
        pass
    return random.choice(FALLBACK_QUOTES)

@app.route('/quote/random', methods=['GET'])
def random_quote():
    quote = fetch_random_quote()
    conn = get_db()
    conn.execute('INSERT INTO quote_history (content, author) VALUES (?, ?)',
                 (quote['content'], quote['author']))
    conn.commit()
    conn.close()
    return jsonify(quote)

@app.route('/quote/history', methods=['GET'])
def history():
    conn = get_db()
    rows = conn.execute('SELECT * FROM quote_history ORDER BY fetched_at DESC LIMIT 20').fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/quote/history', methods=['DELETE'])
def clear_history():
    conn = get_db()
    conn.execute('DELETE FROM quote_history')
    conn.commit()
    conn.close()
    return jsonify({'message': 'History cleared'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5003)
