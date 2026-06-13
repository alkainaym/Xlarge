from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# إنشاء قاعدة بيانات القناة والجدول الخاص بالضيوف تلقائياً
def init_db():
    conn = sqlite3.connect('tv_contacts.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            category TEXT NOT NULL, -- سياسي، اقتصادي، رياضي، إلخ
            specialty TEXT,        -- التخصص الدقيق للضيف
            last_appearance TEXT,  -- تاريخ آخر مداخلة أو ظهور
            notes TEXT             -- ملاحظات فريق الإعداد
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    search_query = request.args.get('search', '')
    conn = sqlite3.connect('tv_contacts.db')
    cursor = conn.cursor()
    
    # محرك بحث مرن للوصول السريع أثناء البث المباشر
    if search_query:
        cursor.execute('''
            SELECT * FROM contacts 
            WHERE name LIKE ? OR specialty LIKE ? OR category LIKE ?
        ''', (f'%{search_query}%', f'%{search_query}%', f'%{search_query}%'))
    else:
        cursor.execute('SELECT * FROM contacts ORDER BY id DESC')
        
    contacts = cursor.fetchall()
    conn.close()
    return render_template('index.html', contacts=contacts, search_query=search_query)

@app.route('/add', methods=['POST'])
def add_contact():
    name = request.form['name']
    phone = request.form['phone']
    category = request.form['category']
    specialty = request.form['specialty']
    last_appearance = request.form['last_appearance']
    notes = request.form['notes']
    
    conn = sqlite3.connect('tv_contacts.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO contacts (name, phone, category, specialty, last_appearance, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (name, phone, category, specialty, last_appearance, notes))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete_contact(id):
    conn = sqlite3.connect('tv_contacts.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM contacts WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)