from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import joblib
import json
import numpy as np
from flask_sqlalchemy import SQLAlchemy
import os
from werkzeug.utils import secure_filename
from flask_mail import Message, Mail

app = Flask(__name__)

# Configure Flask-Mail
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587  # Use the appropriate port
app.config['MAIL_USE_TLS'] = True  # Or MAIL_USE_SSL=True for SSL
app.config['MAIL_USERNAME'] = 'atchukolus@gmail.com'
app.config['MAIL_PASSWORD'] = 'mxcfiqfhbrfzrxks'
app.config['MAIL_DEFAULT_SENDER'] = 'atchukolus@gmail.com'

mail = Mail(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Sathvik%40123@localhost:3306/drug'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
app.config['SECRET_KEY'] = '576879123'

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    mobile = db.Column(db.String(20), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
class profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    mobile = db.Column(db.String(15), nullable=False)
    place = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    height = db.Column(db.Integer, nullable=False)
    weight = db.Column(db.Integer, nullable=False)
    diabetes = db.Column(db.Boolean, nullable=False)
    blood_pressure = db.Column(db.Boolean, nullable=False)
    other_disease = db.Column(db.String(100))
    address = db.Column(db.Text, nullable=False)

# Load the trained model
loaded_model = joblib.load('drugs.pkl')
model = joblib.load('decision_tree_regressor_model.pkl')

# List of all corrected feature labels
all_features = [
    'Itching', 'Vomiting', 'Chest Pain', 'Fever', 'Skin Rashes', 'Continuous Sneezing', 'Cough', 'Weight Loss',
    'Headache', 'Joint and Muscle Pain', 'Runny Nose', 'Fast Heart Rate', 'Sore Throat', 'Shortness of Breath',
    'Fatigue', 'Sweating', 'Body Aches', 'Sensitive to Light and Sound', 'Mood Swings', 'Dizziness', 'Blurred Vision',
    'Body Numbness', 'Swelling', 'Urination Issues', 'Watery Eyes', 'Memory Loss', 'Bowel Movements',
    'Abdominal Pain', 'Loss of Taste and Smell', 'Tooth Pain', 'Yellow Skin and Eyes', 'Bleeding', 'Heartburn',
    'Facial Pressure and Nasal Congestion'
]

@app.route('/')
def index():
    # Check if a user is in the session
    if 'user_id' in session:
        # Redirect to the afterlogin route if a user is in the session
        return redirect(url_for('afterlogin'))
    else:
        # Render the index.html template if no user is in the session
        flash('Please login to access our Drug Dosage Control System','error')
        return render_template('login.html')

@app.route('/about')
def about():
    user = session.get('username')
    return render_template('about.html',user=user)

@app.route('/services')
def services():
    user = session.get('username')
    return render_template('services.html',user=user)

@app.route('/resources')
def resources():
    user = session.get('username')
    return render_template('resources.html',user=user)

@app.route('/contact')
def contact():
    user = session['username']
    # Render your contact page template here
    return render_template('contact.html',user=user)

@app.route('/sendmessage', methods=['POST'])
def send_message():
    user = session['username']
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']
        # Create a new Contact object
        new_contact = Contact(name=name, email=email, message=message)

        # Add the new contact to the database
        db.session.add(new_contact)
        db.session.commit()

        # Send email
        try:
            msg = Message(subject='New message from DRUG DOSAGE CONTROL SYSTEM',
                        recipients=['atchukolus@gmail.com'])  # Admin's email
            msg.body = f"Name: {name}\nEmail: {email}\nMessage: {message}"
            mail.send(msg)
            flash('Mail sent successfully.', 'success')
            return redirect('/contact?status=success')
        except Exception as e:
            flash('Error sending mail','error')
            return redirect('/contact?status=failure')


@app.route('/healthprofile')
def health_profile():
    username = session.get('username')

    if username:
        # Query the database to retrieve user information based on the username
        user = User.query.filter_by(username=username).first()

        if user:
            # Query the profile table based on the user's email
            pro= profile.query.filter_by(email=user.email).first()

            # Pass user and profile data to the template
            return render_template('healthprofile.html', user=user, profile=pro)
        else:
            # Handle the case where the user is not found
            return render_template('error.html', error_message='User not found')

    # Handle the case where there is no username in the session
    return render_template('error.html', error_message='No username in session')

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/healthprofile', methods=['GET', 'POST'])
def chatbot_submit():
    if request.method == 'POST':
        fullname = request.form['fullname']
        email = request.form['email']
        mobile = request.form['mobile']
        place = request.form['place']
        age = int(request.form['age'])
        height = int(request.form['height'])
        weight = int(request.form['weight'])

        # Handle checkbox values
        diabetes = int('diabetes' in request.form)
        blood_pressure = int('Blood pressure' in request.form)
        disease_description = request.form['disesase']
        address = request.form['address']

        avatar = request.files['avatar']
        if avatar.filename != '':
            # Generate file name based on full name
            filename = secure_filename(fullname + '.jpg')
            avatar_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            avatar.save(avatar_path)
            print("Avatar Path:", avatar_path)
        
        # Check if a profile with the given email already exists
        existing_profile = profile.query.filter_by(email=email).first()

        if existing_profile:
            # Update the existing profile
            existing_profile.name = fullname
            existing_profile.mobile = mobile
            existing_profile.place = place
            existing_profile.age = age
            existing_profile.height = height
            existing_profile.weight = weight
            existing_profile.diabetes = diabetes
            existing_profile.blood_pressure = blood_pressure
            existing_profile.other_disease = disease_description
            existing_profile.address = address
        else:
            # Create a new profile
            new_profile = profile(
                name=fullname,
                email=email,
                mobile=mobile,
                place=place,
                age=age,
                height=height,
                weight=weight,
                diabetes=diabetes,
                blood_pressure=blood_pressure,
                other_disease=disease_description,
                address=address
            )
            db.session.add(new_profile)

        db.session.commit()

        return redirect(url_for('index'))

    username = session.get('username')
    user = User.query.filter_by(username=username).first()

    if user:
        return render_template('healthprofile.html', user=user)

    return render_template('error.html', error_message='User not found')

@app.route('/find')
def find_hospitals():
    user = session.get('username')
    return render_template('find.html',user=user)

@app.route('/logout')
def logout():
    # Clear the session to log the user out
    session.clear()
    flash('Logout successful!', 'success')
    # Redirect to the login page
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        fullname = request.form.get('fullname')
        email = request.form.get('email')
        mobile = request.form.get('mobile')
        username = request.form.get('username')
        password = request.form.get('password')
        cpassword = request.form.get('cpassword')

        # Check if the user already exists
        existing_user = User.query.filter_by(email=email).first()
        existing_username = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Email already taken. Choose a different one.', 'error')
        if existing_username:
            flash('User name already taken. Choose a different one.', 'error')
        digit=False                          
        upper=False
        lower=False                          
        cond1=len(password)>=8 and not(password.isalnum())          
        for i in password:
            if i.isupper():
                upper=True                                         
                break                                             
        for i in password:
            if i.islower():                                                                           
                lower=True                                        
                break
        for i in password:
            if i.isdigit():                                        
                digit=True                                        
                break

        if cond1 and upper and lower and digit and password == cpassword:
            new_user = User(fullname=fullname, email=email, mobile=mobile, username=username, password=password)
            db.session.add(new_user)
            db.session.commit()
            msg = Message(subject='NEW USER REGISTERED IN DRUG DOSAGE CONTROL SYSTEM',
                    recipients=['atchukolus@gmail.com'])  # Admin's email
            msg.body = f"Name: {new_user.username}\nEmail: {new_user.email}\nMobile No: {new_user.mobile}"
            mail.send(msg)
            flash('Account created successfully. You can now log in.', 'success')
            return redirect(url_for('login'))
        else:
            if len(password)<8:
                flash('Password must contain atleast 8 characters', 'error')
            if(password.isalnum()):
                flash('Password must contain atleast one special character', 'error')
            if(digit==False):
                flash('Password must contain atleast one digit', 'error')
            if(upper==False and lower==False):
                flash('Password must contain alphabet', 'error')
            else:
                if(upper==False):
                    flash('Password must contain atleast one uppercase letter', 'error')
                if(lower==False):
                    flash('Password must contain atleast one lowercase letter', 'error')
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and user.password==password:
            # Valid login, store user information in session
            session['user_id'] = user.email
            session['username']= user.username
            flash('Login successful!', 'success')
            return redirect(url_for('afterlogin'))  # Redirect to a dashboard or any other page after successful login
        else:
            flash('Login failed. Check your username and password.', 'error')

    return render_template('login.html')

@app.route('/forgotpwd', methods=['GET','POST'])
def forgotpwd():
    if request.method == 'POST':
        username = request.form['username']
        npassword = request.form['npassword']
        cpassword = request.form['cpassword']

        user = User.query.filter_by(username=username).first()
        digit=False                          
        upper=False
        lower=False                          
        cond1=len(npassword)>=8 and not(npassword.isalnum())          
        for i in npassword:
            if i.isupper():
                upper=True                                         
                break                                             
        for i in npassword:
            if i.islower():                                                                           
                lower=True                                        
                break
        for i in npassword:
            if i.isdigit():                                        
                digit=True                                        
                break
        if cond1 and upper and lower and digit and user and npassword and cpassword and npassword==cpassword:
            user.password=cpassword
            db.session.commit()
            flash('Password changed successfully.', 'success')
            return redirect(url_for('login'))
        else:
            if npassword!=cpassword:
                flash('Passwords should match', 'error')
            if not user:
                flash('Username not found', 'error')
            if len(npassword)<8:
                flash('Password must contain atleast 8 characters', 'error')
            if(npassword.isalnum()):
                flash('Password must contain atleast one special character', 'error')
            if(digit==False):
                flash('Password must contain atleast one digit', 'error')
            if(upper==False and lower==False):
                flash('Password must contain alphabet', 'error')
            else:
                if(upper==False):
                    flash('Password must contain atleast one uppercase letter', 'error')
                if(lower==False):
                    flash('Password must contain atleast one lowercase letter', 'error')
    return render_template('forgotpwd.html')

@app.route('/afterlogin')
def afterlogin():
    # Check if the user is logged in
    if 'user_id' in session:
        # Render the after login page
        user = session.get('username')
        return render_template('afterlogin.html',user=user)
    else:
        # If the user is not logged in, redirect to the login page
        return redirect(url_for('login'))

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if request.method == 'POST':
        selected_features = {}

        # Handle checkboxes
        selected_features['checkbox_features'] = request.form.getlist('features')

        # Combine all features for prediction
        features = np.zeros(len(all_features))
        for i, feature in enumerate(all_features):
            if feature in selected_features['checkbox_features']:
                features[i] = 1
        print(features)
        # Reshape the array for prediction
        features_encoded = np.array(features).reshape(1, -1)

        # Make predictions using the loaded model
        predicted_condition = loaded_model.predict(features_encoded)
        with open('disease.json', 'r') as file:
            diseases_data = json.load(file)
        # Extract the diseases options from the JSON data
        diseases_options = [(disease_id, disease_name) for disease_id, disease_name in diseases_data[0].items()]
        # Initialize condition variable
        condition = None
        with open('drug.json', 'r') as file:
            drugs_data = json.load(file)
        drugs = [(i, drug_data) for i, drug_data in drugs_data[0].items()]
        # Check if the predicted_condition matches any disease_id
        for disease_id, disease_name in diseases_options:
            if int(disease_id) == predicted_condition[0]:
                condition = disease_name
                break
        user = session.get('username')
        return render_template('result.html', condition=condition,features=features,disease_id=predicted_condition[0],drugs=drugs[4*int(disease_id):4*int(disease_id)+4], user=user)
    else:
        with open('disease.json', 'r') as file:
            diseases_data = json.load(file)
        # Extract the diseases options from the JSON data
        diseases_options = [(disease_id, disease_name) for disease_id, disease_name in diseases_data[0].items()]
        # Render the template with all_features and diseases_options
        user = session.get('username')
        return render_template('predict.html', all_features=all_features, diseases=diseases_options, user=user)

@app.route('/drug', methods=['POST', 'GET'])
def drug():
    user = session['username']
    if request.method == 'POST':
        # Assuming you are extracting the form data
        features = request.form.get('features')

        # Removing brackets and periods
        cleaned_array = features.replace("[", "").replace("]", "").replace(".", "")

        # Splitting the string into a list separated by commas
        cleaned_list = cleaned_array.split()

        appended_list = []
        disease_id = request.form.get('disease_id')
        try:
            disease_id = int(disease_id)
            
        except ValueError:
            try:
                disease_id = float(disease_id)
            except ValueError:
                pass
        drug = request.form.get('drug')
        age = request.form.get('age')
        session['drug'] = drug

               # Create a list to hold all the values
        appended_list.append(int(drug))
        appended_list.append(int(age))
        print(disease_id,drug,age)
        all_values = appended_list
        features_encoded = np.array(all_values).reshape(1, -1)
        predicted_condition = model.predict(features_encoded)
        with open('drug.json', 'r') as file:
            drugs_data = json.load(file)
        drugs = [(i, drug_data) for i, drug_data in drugs_data[0].items()]

        # Render template and pass the values
        return render_template('drug.html', all_values=predicted_condition, drug=drugs[int(drug)][1], user=user)
    else:
        return 'Invalid Request'
    
@app.route('/drug/analysis', methods = ['GET','POST'])
def druganalysis():
    if request.method == 'POST':
        drug = session['drug']
        with open('drug.json', 'r') as file:
            drugs_data = json.load(file)
        drugs = [(i, drug_data) for i, drug_data in drugs_data[0].items()]

        with open('dosage.json', 'r') as file:
            dosages_data = json.load(file)

        with open('conditions.json', 'r') as file:
            conditions_data = json.load(file)
        username = session.get('username')
        user = User.query.filter_by(username=username).first()  
        return render_template('analysis.html', drug_id = drug, dosage_data = dosages_data, conditions_data = conditions_data, drug=drugs[int(drug)][1], user = user)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=False)
