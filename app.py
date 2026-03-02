from flask import Flask, flash, render_template, request, redirect, url_for
from otp import genotp
from cmail import send_mail
from stoken import encode,decode
app = Flask(__name__)
app.secret_key = 'codegnan@123'
users = {}
@app.route('/',methods=['POST','GET'])
def home():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['pass']
        if email not in users or users[email]['password'] != password:
            flash('Invalid email or password')
            return redirect(url_for('login',users=encode(data=users)))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        uname = request.form['username']
        password = request.form['password']
        date = request.form['dob']
        cpassword = request.form['confirm_password']
        city = request.form['city']
        nationality = request.form['nationality']
        pincode = request.form['pincode']
        state= request.form['state']
        address = request.form['address']
        gotp = genotp()
        userlist={'email':email,'username':uname,'password':password,'date':date,'city':city,'nationality':nationality,'pincode':pincode,'state':state,'address':address,'gotp':gotp}
        if email in users:
            flash('Email already exists')
            return render_template('register.html')
        elif password != cpassword:
            flash('Passwords do not match')
            return render_template('register.html')
        else:
            subject = 'OTP for Event Registration'
            body = f'Use this OTP for registration: {gotp}'
            send_mail(to=email, subject=subject, body=body)
            flash('OTP sent to your email')
            return redirect(url_for('otp', userlist=encode(data=userlist)))
    return render_template('register.html')

@app.route('/otp/<userlist>', methods=['GET', 'POST'])
def otp(userlist):
    user = {}
    user=decode(data=userlist)
    print(user)
    if request.method == 'POST':
        otp_entered = request.form['otp']
        if otp_entered == user['gotp']:
            users[user['email']] = {
                'user_name': user['username'],
                'password': user['password'],
                'dob': user['date'],
                'city': user['city'],
                'participated_events': []
            }
            print(users)
            flash('Registration successful')
            return redirect(url_for('login', users=encode(data=users)))
        else:
            flash('Incorrect OTP')
    return render_template('otp.html')
@app.route('/login/<users>', methods=['GET', 'POST'])
def login(users):
    users = decode(data=users)
    print(users)
    if request.method == 'POST':
        emails = request.form['email']
        passwords = request.form['pass']
        if emails not in users:
            flash('Email not found')
            return render_template('login.html')
        elif  users[emails]['password'] != passwords:
            flash('Invalid password')
            return render_template('index.html')
        else:
            return redirect(url_for('dashboard',emails=encode(emails)))
    return render_template('index.html')

@app.route('/dashboard/<emails>', methods=['GET', 'POST'])
def dashboard(emails):
    global users
    email = decode(data=emails)
    name = users[email]['user_name']
    cards = {
    'card1': {
        'date': 'Sat, 14 Jun',
        'title': 'Rajasekhar Mamidanna Live',
        'venue': 'Vivanta, MG Road',
        'category': 'Stand up Comedy',
        'price': '₹499 onwards'
    },
    'card2': {
        'date': 'Sun, 15 Jun',
        'title': 'Kanan Gill Standup Special',
        'venue': 'Phoenix Arena',
        'category': 'Stand up Comedy',
        'price': '₹599 onwards'
    },
    'card3': {
        'date': 'Fri, 20 Jun',
        'title': 'Music Night with Arijit',
        'venue': 'Shilpakala Vedika',
        'category': 'Music Concert',
        'price': '₹999 onwards'
    },
    'card4': {
        'date': 'Sat, 21 Jun',
        'title': 'Art & Craft Workshop',
        'venue': 'Lamakaan',
        'category': 'Workshop',
        'price': '₹299 onwards'
    }
}
    image = url_for('static', filename='et00135461-qwtgywhtju-portrait.avif')
    image1 = url_for('static', filename='et00135711-eppyfgqmzv-portrait.avif')
    image2 = url_for('static', filename='et00312421-mzmjfachrd-portrait.avif')
    image3 = url_for('static', filename='et00349988-mrkcjjzlek-portrait.avif')
    image4 = url_for('static', filename='et00355125-vkjjlepyxr-portrait.avif')
    image5 = url_for('static', filename='et00384155-aqruzcmmrj-portrait.avif')
    if request.method == 'POST':
        card = request.form.get('card')
        print(card)
        if card and card not in users[email]['participated_events']:
            users[email]['participated_events'].append(card)
            flash('You have successfully registered for the event')
            print(users[email]['participated_events'])
            return render_template('dashboard.html', email=email, name=name, image=image, image1=image1, image2=image2, image3=image3, image4=image4, image5=image5, cards=cards)
        # Redirect to participants list when the button is clicked
        if request.form.get('show_participants'):
            return redirect(url_for('participants_list'))
        
    return render_template('dashboard.html',email=email, name=name, image=image, image1=image1, image2=image2, image3=image3, image4=image4, image5=image5,cards=cards)
@app.route('/logout')
def logout():
    flash('You have been logged out')
    return redirect(url_for('home'))
@app.route('/participants_list', methods=['GET', 'POST'])
def participants_list():
    count_card1=0
    count_card2=0
    count_card3=0
    count_card4=0
    emails_with_card1 = [email for email, info in users.items() if 'card1' in info['participated_events']]
    emails_with_card2 = [email for email, info in users.items() if 'card2' in info['participated_events']]
    emails_with_card3 = [email for email, info in users.items() if 'card3' in info['participated_events']]
    emails_with_card4 = [email for email, info in users.items() if 'card4' in info['participated_events']]
    for email,user in users.items():
        if 'card1' in user['participated_events']:
            count_card1=count_card1+1
        if 'card2' in user['participated_events']:
            count_card2=count_card2+1
        if 'card3' in user['participated_events']:
            count_card3=count_card3+1
        if 'card4' in user['participated_events']:
            count_card4=count_card4+1
    total= count_card1 + count_card2 + count_card3 + count_card4
    flash(f'Total participantions: {total}')
    return render_template('participants_list.html', emails_with_card1=emails_with_card1, emails_with_card2=emails_with_card2, emails_with_card3=emails_with_card3, emails_with_card4=emails_with_card4)

# @app.route('/participate', methods=['GET', 'POST'])
# def participate():
#     if request.method == 'POST':
#         card= request.form['card']
#         email = session.get('email')
#         if not email:
#             flash('Please log in to participate')
#             return redirect(url_for('login'))
#         elif card not in users[email]['participated_events']:
#             users[email]['participated_events'].append(card)
#             flash('You have successfully registered for the event')
#             print(users)
#             return redirect(url_for('dashboard', users=encode(data=users), emails=encode(email)))
#         # Handle the registration logic here
#         # return 'Registration successful'
#     return render_template('dashboard.html', users=users)
if __name__ == '__main__':
    app.run(debug=True)

