from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rideshare.db'
db = SQLAlchemy(app)

# ------------------ Models ------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)

class Ride(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    driver = db.Column(db.String(80))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    habits = db.Column(db.String(10))
    docs = db.Column(db.String(10))
    whatsapp = db.Column(db.String(20))
    mobile = db.Column(db.String(20))
    origin = db.Column(db.String(80))
    destination = db.Column(db.String(80))
    date = db.Column(db.String(20))
    seats = db.Column(db.Integer)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# ------------------ Routes ------------------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return "Username already taken. Please choose another."

        hashed_pw = generate_password_hash(password)
        user = User(username=username, password=hashed_pw)
        db.session.add(user)
        db.session.commit()

        session['user'] = username
        return redirect(url_for('post'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session['user'] = username
            return redirect(url_for('post'))
        else:
            return "Invalid credentials. Please try again."

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

@app.route('/post', methods=['GET', 'POST'])
def post():
    if 'user' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        user = User.query.filter_by(username=session['user']).first()
        ride = Ride(
            driver=request.form['driver'],
            age=request.form['age'],
            gender=request.form['gender'],
            habits=request.form['habits'],
            docs=request.form['docs'],
            whatsapp=request.form['whatsapp'],
            mobile=request.form['mobile'],
            origin=request.form['origin'],
            destination=request.form['destination'],
            date=request.form['date'],
            seats=request.form['seats'],
            user_id=user.id
        )
        db.session.add(ride)
        db.session.commit()
        return redirect(url_for('search'))
    return render_template('post.html')

@app.route('/search', methods=['GET', 'POST'])
def search():
    results = []
    if request.method == 'POST':
        origin = request.form['origin'].lower()
        destination = request.form['destination'].lower()
        results = Ride.query.filter_by(origin=origin, destination=destination).all()
    return render_template('search.html', results=results)

@app.route('/profile')
def profile():
    if 'user' not in session:
        return redirect(url_for('login'))

    user = User.query.filter_by(username=session['user']).first()
    rides = Ride.query.filter_by(user_id=user.id).all()

    return render_template('profile.html', rides=rides)

# ------------------ Run App ------------------

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
