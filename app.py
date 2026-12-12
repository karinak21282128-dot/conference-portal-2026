from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_gia'

def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
   
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY, login TEXT UNIQUE, password TEXT, fio TEXT, phone TEXT, email TEXT, role TEXT DEFAULT 'user')''')
   
    c.execute('''CREATE TABLE IF NOT EXISTS rooms 
                 (id INTEGER PRIMARY KEY, name TEXT, type TEXT)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS requests 
                 (id INTEGER PRIMARY KEY, user_id INTEGER, room_id INTEGER, date TEXT, payment TEXT, status TEXT DEFAULT 'Новая', review TEXT, 
                 FOREIGN KEY(user_id) REFERENCES users(id), FOREIGN KEY(room_id) REFERENCES rooms(id))''')
    
    
    c.execute('SELECT COUNT(*) FROM rooms')
    if c.fetchone()[0] == 0:
        rooms = [
            ('Аудитория 101', 'Аудитория'),
            ('Коворкинг "Точка кипения"', 'Коворкинг'),
            ('Кинозал "Октябрь"', 'Кинозал'),
           
        ]
        c.executemany('INSERT INTO rooms (name, type) VALUES (?, ?)', rooms)
    
    
    c.execute('SELECT * FROM users WHERE login = "Conf2027"')
    if not c.fetchone():
        c.execute('INSERT INTO users (login, password, fio, phone, email, role) VALUES (?, ?, ?, ?, ?, ?)', 
                  ('Conf2027', 'Demo77', 'Администратор', '8(999)999-99-99', 'admin@conf.ru', 'admin'))
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        login = request.form['login']
        password = request.form['password']
        fio = request.form['fio']
        phone = request.form['phone']
        email = request.form['email']
        
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        try:
            c.execute('INSERT INTO users (login, password, fio, phone, email) VALUES (?, ?, ?, ?, ?)', 
                      (login, password, fio, phone, email))
            conn.commit()
            flash('Пользователь успешно создан! Теперь вы можете войти.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Этот логин уже занят!', 'danger')
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login = request.form['login']
        password = request.form['password']
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('SELECT id, role FROM users WHERE login=? AND password=?', (login, password))
        user = c.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user[0]
            session['role'] = user[1]
            if user[1] == 'admin':
                return redirect(url_for('admin'))
            return redirect(url_for('dashboard'))
        else:
            flash('Неверный логин или пароль!', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''SELECT r.id, r.date, r.payment, r.status, r.review, rm.name 
                 FROM requests r JOIN rooms rm ON r.room_id = rm.id 
                 WHERE r.user_id = ? ORDER BY r.id DESC''', (session['user_id'],))
    requests = c.fetchall()
    conn.close()
    return render_template('dashboard.html', requests=requests)

@app.route('/create_request', methods=['GET', 'POST'])
def create_request():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        room_id = request.form['room_id']
        date = request.form['date']
        payment = request.form['payment']
        
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('INSERT INTO requests (user_id, room_id, date, payment) VALUES (?, ?, ?, ?)', 
                  (session['user_id'], room_id, date, payment))
        conn.commit()
        conn.close()
        flash('Заявка успешно отправлена на рассмотрение!', 'success')
        return redirect(url_for('dashboard'))
    
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('SELECT id, name FROM rooms')
    rooms = c.fetchall()
    conn.close()
    return render_template('create_request.html', rooms=rooms)

@app.route('/admin')
def admin():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Доступ только для администратора!', 'danger')
        return redirect(url_for('login'))
        
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''SELECT r.id, u.fio, u.phone, rm.name, r.date, r.payment, r.status 
                 FROM requests r 
                 JOIN users u ON r.user_id = u.id 
                 JOIN rooms rm ON r.room_id = rm.id 
                 ORDER BY r.id DESC''')
    requests = c.fetchall()
    conn.close()
    return render_template('admin.html', requests=requests)

@app.route('/update_status/<int:req_id>/<status>')
def update_status(req_id, status):
    if 'user_id' in session and session.get('role') == 'admin':
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('UPDATE requests SET status = ? WHERE id = ?', (status, req_id))
        conn.commit()
        conn.close()
    return redirect(url_for('admin'))

@app.route('/leave_review/<int:req_id>', methods=['POST'])
def leave_review(req_id):
    if 'user_id' in session:
        review = request.form['review']
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('UPDATE requests SET review = ? WHERE id = ? AND status = "Завершено"', (review, req_id))
        conn.commit()
        conn.close()
        flash('Спасибо за ваш отзыв!', 'success')
    return redirect(url_for('dashboard'))
@app.route('/clear_requests')
def clear_requests():
    if 'user_id' in session and session.get('role') == 'admin':
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('DELETE FROM requests') 
        conn.commit()
        conn.close()
        flash('Все заявки успешно удалены!', 'success')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)