import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, jsonify, abort

app = Flask(__name__)
DB = os.environ.get('DATABASE_PATH', os.path.join(os.path.dirname(__file__), 'tickets.db'))
PRIORITIES = ('Low', 'Medium', 'High')
STATUSES = ('Open', 'In Progress', 'Resolved')

def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db

with connect() as db:
    db.execute('''CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL, description TEXT NOT NULL,
        priority TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Open',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')

@app.get('/')
def index():
    with connect() as db:
        tickets = db.execute('SELECT * FROM tickets ORDER BY id DESC').fetchall()
    counts = {s: sum(t['status'] == s for t in tickets) for s in STATUSES}
    return render_template('index.html', tickets=tickets, counts=counts, statuses=STATUSES, priorities=PRIORITIES)

@app.post('/tickets')
def create():
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    priority = request.form.get('priority')
    if not title or not description or priority not in PRIORITIES:
        abort(400)
    with connect() as db:
        db.execute('INSERT INTO tickets (title, description, priority) VALUES (?, ?, ?)', (title, description, priority))
    return redirect(url_for('index'))

@app.post('/tickets/<int:ticket_id>/status')
def update(ticket_id):
    status = request.form.get('status')
    if status not in STATUSES:
        abort(400)
    with connect() as db:
        db.execute('UPDATE tickets SET status = ? WHERE id = ?', (status, ticket_id))
    return redirect(url_for('index'))

@app.post('/tickets/<int:ticket_id>/delete')
def delete(ticket_id):
    with connect() as db:
        db.execute('DELETE FROM tickets WHERE id = ?', (ticket_id,))
    return redirect(url_for('index'))

@app.get('/health')
def health():
    try:
        with connect() as db:
            db.execute('SELECT 1 FROM tickets LIMIT 1').fetchone()
        return jsonify(status='healthy'), 200
    except sqlite3.Error:
        return jsonify(status='unhealthy'), 503

@app.route("/version")
def version():
    return {
        "application": "IT Support Ticket System",
        "version": "1.0.2"
    }, 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '8000')))
