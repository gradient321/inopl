from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)
login_manager = LoginManager(app)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(50))
    role = db.Column(db.String(20)) # 'admin' или 'user'
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- МАРШРУТЫ ---

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('admin' if user.role == 'admin' else 'dashboard'))
    return render_template('login.html')


@app.route('/admin', methods=['GET', 'POST'])
@login_required
def admin():
    if current_user.role != 'admin':
        return "Доступ запрещен"

    if request.method == 'POST':
        new_user = User(
            username=request.form['username'],
            password=request.form['password'],
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            role='user'
        )
        db.session.add(new_user)
        db.session.commit()
        flash(f'Пользователь {new_user.username} успешно создан!')

    return render_template('admin.html')


@app.route('/dashboard')
@login_required
def dashboard():
    data = {
        "epochs": [1, 2, 3, 4, 5],
        "accuracy": [0.6, 0.75, 0.82, 0.88, 0.91],
        "classes": ["Ацтеки", "Майя", "Инки", "Египет"],
        "counts": [150, 120, 100, 200]
    }
    return render_template('dashboard.html', data=data)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(role='admin').first():
            first_admin = User(
                username='admin',
                password='admin',
                role='admin',
                first_name='Системный',
                last_name='Администратор'
            )
            db.session.add(first_admin)
            db.session.commit()
            print("Создан начальный аккаунт: admin / admin")
    app.run(debug=True)

