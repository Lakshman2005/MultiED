from flask import Flask, render_template, jsonify, request, redirect, url_for, session, flash
import numpy as np
from agent import Agent
from environment import EducationEnv
import os
import database as db
import base64
import io
from PIL import Image

app = Flask(__name__, 
            template_folder=os.path.join(os.path.dirname(__file__), '../templates'), 
            static_folder=os.path.join(os.path.dirname(__file__), '../static'))
app.secret_key = 'super_secret_key_for_multied'

# Initialize DB
db.init_db()

# Initialize Environment and Agent
env = EducationEnv()
agent = Agent(state_dim=env.state_dim, action_dim=env.action_dim)

@app.route('/')
def root():
    return render_template('home.html')

@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        if db.create_user(username, email, password):
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Username or email already exists.', 'error')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = db.verify_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f'Welcome back, {user["username"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))

@app.route('/learning')
def learning():
    if 'user_id' not in session:
        flash('Please log in to access the learning module.', 'error')
        return redirect(url_for('login'))
    return render_template('learning.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    logs = db.get_user_logs(session['user_id'])
    return render_template('dashboard.html', logs=logs)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/features')
def features():
    return render_template('features.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/api/reset', methods=['POST'])
def reset():
    state = env.reset()
    return jsonify({'state': state.tolist()})

@app.route('/api/action', methods=['POST'])
def get_action():
    data = request.json
    state = np.array(data['state'])
    action_idx = agent.get_action(state)
    action_name = env.action_space[action_idx]
    return jsonify({'action_idx': action_idx, 'action_name': action_name})

@app.route('/api/step', methods=['POST'])
def step():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    action_idx = data['action_idx']
    current_state = np.array(data['state'])
    user_feedback = {
        'engagement': float(data['engagement']),
        'score': float(data['score']),
        'time': float(data['time'])
    }
    
    next_state, reward, done, info = env.step(action_idx, user_feedback)
    agent.remember(current_state, action_idx, reward, next_state, done)
    agent.train()
    
    # Log to DB
    db.log_interaction(
        session['user_id'], 
        user_feedback['engagement'], 
        user_feedback['score'], 
        env.action_space[action_idx]
    )
    
    return jsonify({
        'next_state': next_state.tolist(),
        'reward': reward,
        'done': done,
        'visual_score': info.get('visual_score', 0.5)
    })

@app.route('/api/analyze_frame', methods=['POST'])
def analyze_frame():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    data = request.json
    if 'image' not in data:
        return jsonify({'error': 'No image data provided'}), 400
        
    try:
        # Decode base64 image
        image_data = data['image']
        # Remove the data URL prefix if present (e.g., 'data:image/jpeg;base64,')
        if ',' in image_data:
            image_data = image_data.split(',')[1]
            
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Process the frame
        engagement_score = env.process_real_frame(image)
        
        return jsonify({'engagement': engagement_score})
    except Exception as e:
        print(f"Error analyzing frame: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
