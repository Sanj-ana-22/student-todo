from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
import tempfile
from datetime import datetime

DB_PATH = os.path.join(tempfile.gettempdir(), 'todo.db')

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS tasks
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  task TEXT NOT NULL,
                  done INTEGER DEFAULT 0)''')
    conn.commit()
    conn.close()

init_db()

# Home page 
@app.route('/')
def index():
    current_filter = request.args.get('filter', 'all')

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    if current_filter == 'pending':
        c.execute('SELECT * FROM tasks WHERE done = 0 ORDER BY id DESC')
    elif current_filter == 'completed':
        c.execute('SELECT * FROM tasks WHERE done = 1 ORDER BY id DESC')
    else:
        current_filter = 'all'
        c.execute('SELECT * FROM tasks ORDER BY done ASC, id DESC')
    tasks = c.fetchall()

    c.execute('SELECT COUNT(*) FROM tasks')
    total = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM tasks WHERE done = 1')
    completed = c.fetchone()[0]
    conn.close()

    counts = {
        'all': total,
        'pending': total - completed,
        'completed': completed,
    }
    percent = round(completed / total * 100) if total > 0 else 0
    today = datetime.now().strftime('%A, %d %B')

    return render_template('index.html',
                           tasks=tasks,
                           current_filter=current_filter,
                           counts=counts,
                           percent=percent,
                           today=today)

@app.route('/add', methods=['POST'])
def add():
    task = request.form['task']
    if task.strip() != "":
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('INSERT INTO tasks (task) VALUES (?)', (task.strip(),))
        conn.commit()
        conn.close()
    return redirect(url_for('index', filter=request.form.get('filter', 'all')))

@app.route('/complete/<int:id>')
def complete(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('UPDATE tasks SET done = 1 WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index', filter=request.args.get('filter', 'all')))

@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM tasks WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index', filter=request.args.get('filter', 'all')))

if __name__ == '__main__':
    app.run(debug=True)