import os
from flask import Flask, render_template, url_for, request, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'wiki-secret-key-2026'

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'wiki.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- МОДЕЛИ ---
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Distro(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    logo_url = db.Column(db.String(300))
    short_desc = db.Column(db.String(255))
    full_desc = db.Column(db.Text, nullable=False)
    package_type = db.Column(db.String(50))
    desktop_env = db.Column(db.String(50))
    website = db.Column(db.String(200))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- МАРШРУТЫ ---
@app.route('/')
def index():
    distros = Distro.query.order_by(Distro.name).all()
    return render_template('index.html', distros=distros)

@app.route('/distro/<int:id>')
def distro_detail(id):
    distro = Distro.query.get_or_404(id)
    return render_template('distro.html', distro=distro)

@app.route('/search')
def search():
    query = request.args.get('q', '')
    results = Distro.query.filter(Distro.name.contains(query)).all() if query else []
    return render_template('index.html', distros=results, query=query)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('index'))
        flash('Ошибка доступа')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if User.query.filter_by(username=request.form['username']).first():
            flash('Имя занято')
            return redirect(url_for('register'))
        new_user = User(username=request.form['username'], password=request.form['password'])
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('index'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_distro():
    if request.method == 'POST':
        new_d = Distro(name=request.form['name'], logo_url=request.form['logo_url'],
                       short_desc=request.form['short_desc'], full_desc=request.form['full_desc'],
                       package_type=request.form['package_type'], desktop_env=request.form['desktop_env'],
                       website=request.form['website'])
        db.session.add(new_d)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add.html', distro=None)

@app.route('/distro/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_distro(id):
    d = Distro.query.get_or_404(id)
    if request.method == 'POST':
        d.name, d.logo_url = request.form['name'], request.form['logo_url']
        d.short_desc, d.full_desc = request.form['short_desc'], request.form['full_desc']
        d.package_type, d.desktop_env = request.form['package_type'], request.form['desktop_env']
        d.website = request.form['website']
        db.session.commit()
        return redirect(url_for('distro_detail', id=d.id))
    return render_template('add.html', distro=d)

@app.route('/distro/<int:id>/delete')
@login_required
def delete_distro(id):
    db.session.delete(Distro.query.get_or_404(id))
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == "__main__":
    with app.app_context(): db.create_all()
    app.run(debug=True)