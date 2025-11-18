from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_from_directory
import json
import os
import hashlib
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'kareem-t3dom-2025-secret-key'
app.config['TEMPLATES_AUTO_RELOAD'] = True

# ملف قاعدة البيانات
DB_FILE = 'users.json'

def load_users():
    """تحميل المستخدمين من ملف JSON"""
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        # إنشاء مستخدمين تجريبيين إذا لم يكن الملف موجوداً
        demo_users = {
            "user1": {"code": "code123", "device_id": None, "is_active": True, "full_name": "محمد أحمد"},
            "user2": {"code": "code456", "device_id": None, "is_active": True, "full_name": "أحمد محمود"},
            "user3": {"code": "code789", "device_id": None, "is_active": True, "full_name": "ياسمين علي"},
            "user4": {"code": "code101", "device_id": None, "is_active": True, "full_name": "فاطمة حسن"},
            "user5": {"code": "code112", "device_id": None, "is_active": True, "full_name": "خالد إبراهيم"},
            "user6": {"code": "code131", "device_id": None, "is_active": True, "full_name": "سارة محمد"},
            "user7": {"code": "code415", "device_id": None, "is_active": True, "full_name": "عمر عبدالله"},
            "user8": {"code": "code161", "device_id": None, "is_active": True, "full_name": "نورا سعيد"},
            "user9": {"code": "code718", "device_id": None, "is_active": True, "full_name": "يوسف كمال"},
            "user10": {"code": "code919", "device_id": None, "is_active": True, "full_name": "لمى رضا"}
        }
        save_users(demo_users)
        return demo_users

def save_users(users):
    """حفظ المستخدمين في ملف JSON"""
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=4)

def get_client_device_id():
    """إنشاء معرف فريد للجهاز"""
    user_agent = request.headers.get('User-Agent', '')
    accept_language = request.headers.get('Accept-Language', '')
    remote_addr = request.remote_addr
    device_string = f"{user_agent}{accept_language}{remote_addr}"
    return hashlib.md5(device_string.encode()).hexdigest()

# Routes
@app.route('/')
def index():
    """الصفحة الرئيسية - من المجلد الرئيسي"""
    return send_from_directory('.', 'index.html')

@app.route('/login', methods=['POST'])
def login():
    """معالجة تسجيل الدخول"""
    username = request.form.get('username')
    code = request.form.get('code')
    
    users = load_users()
    
    if username in users and users[username]['is_active']:
        user = users[username]
        
        if user['code'] == code:
            current_device_id = get_client_device_id()
            
            # إذا كان المستخدم مسجل بالفعل على جهاز آخر
            if user['device_id'] and user['device_id'] != current_device_id:
                flash('❌ هذا الحساب مسجل بالفعل على جهاز آخر!', 'error')
                return redirect('/')
            
            # إذا كان أول دخول، تسجيل الجهاز
            if not user['device_id']:
                users[username]['device_id'] = current_device_id
                save_users(users)
                flash('✅ تم تسجيل الجهاز بنجاح!', 'success')
            else:
                flash('✅ تم تسجيل الدخول بنجاح!', 'success')
            
            session['user_id'] = username
            session['username'] = username
            session['full_name'] = user.get('full_name', username)
            return redirect('/dashboard')  # التحويل لـ dashboard بعد تسجيل الدخول
    
    flash('❌ اسم المستخدم أو الكود غير صحيح!', 'error')
    return redirect('/')

@app.route('/dashboard')
def dashboard():
    """لوحة التحكم - بتكون محمية"""
    if 'user_id' not in session:
        return redirect('/')  # إذا مش مسجل دخول روح لـ index
    return render_template('dashboard.html')

@app.route('/courses')
def courses():
    """صفحة الكورسات"""
    if 'user_id' not in session:
        return redirect('/')
    return render_template('courses.html')

@app.route('/apps')
def apps():
    """صفحة التطبيقات والأدوات"""
    if 'user_id' not in session:
        return redirect('/')
    return render_template('apps.html')

@app.route('/contact')
def contact():
    """صفحة تواصل مع المطور"""
    if 'user_id' not in session:
        return redirect('/')
    return render_template('contact.html')

@app.route('/profile')
def profile():
    """صفحة الملف الشخصي"""
    if 'user_id' not in session:
        return redirect('/')
    
    users = load_users()
    user_data = users.get(session['user_id'], {})
    
    return render_template('profile.html', user_data=user_data)

@app.route('/get_user_data')
def get_user_data():
    """جلب بيانات المستخدم لـ AJAX"""
    if 'user_id' not in session:
        return jsonify({'error': 'غير مصرح'})
    
    users = load_users()
    user_data = users.get(session['user_id'], {})
    
    return jsonify({
        'username': session['user_id'],
        'full_name': user_data.get('full_name', ''),
        'join_date': '2024'
    })

@app.route('/logout')
def logout():
    """تسجيل الخروج"""
    session.clear()
    flash('✅ تم تسجيل الخروج بنجاح!', 'success')
    return redirect('/')  # بعد التسجيل الخروج بيرجع للصفحة الرئيسية

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)