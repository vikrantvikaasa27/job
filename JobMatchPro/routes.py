import os
from flask import render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from app import app, db
from models import User, JobDescription, Resume, Match
import logging

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Configure upload settings
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'doc', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please provide both email and password.', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user, remember=True)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not all([name, email, password]):
            flash('Please fill in all fields.', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email address already registered.', 'error')
            return render_template('register.html')
        
        user = User(name=name, email=email)
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            logging.error(f"Registration error: {e}")
            flash('An error occurred during registration. Please try again.', 'error')
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get statistics
    total_jds = JobDescription.query.filter_by(user_id=current_user.id).count()
    total_resumes = Resume.query.filter_by(user_id=current_user.id).count()
    total_matches = Match.query.join(JobDescription).filter(JobDescription.user_id == current_user.id).count()
    
    # Get recent job descriptions
    job_descriptions = JobDescription.query.filter_by(user_id=current_user.id)\
                                          .order_by(JobDescription.created_at.desc())\
                                          .all()
    
    return render_template('dashboard.html', 
                         total_jds=total_jds,
                         total_resumes=total_resumes,
                         total_matches=total_matches,
                         job_descriptions=job_descriptions)

@app.route('/upload_jd', methods=['POST'])
@login_required
def upload_jd():
    title = request.form.get('title')
    description = request.form.get('description')
    short_description = request.form.get('short_description')
    
    if not all([title, description, short_description]):
        flash('Please fill in all fields.', 'error')
        return redirect(url_for('dashboard'))
    
    jd = JobDescription(
        title=title,
        description=description,
        short_description=short_description,
        user_id=current_user.id
    )
    
    try:
        db.session.add(jd)
        db.session.commit()
        flash('Job description uploaded successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        logging.error(f"JD upload error: {e}")
        flash('An error occurred while uploading the job description.', 'error')
    
    return redirect(url_for('dashboard'))

@app.route('/job/<int:job_id>')
@login_required
def job_detail(job_id):
    jd = JobDescription.query.filter_by(id=job_id, user_id=current_user.id).first_or_404()
    
    # Get matches for this job description
    matches = Match.query.filter_by(job_description_id=job_id)\
                        .join(Resume)\
                        .order_by(Match.score.desc())\
                        .all()
    
    return render_template('job_detail.html', job_description=jd, matches=matches)

@app.route('/upload_resume/<int:job_id>', methods=['POST'])
@login_required
def upload_resume(job_id):
    jd = JobDescription.query.filter_by(id=job_id, user_id=current_user.id).first_or_404()
    
    if 'resume' not in request.files:
        flash('No file selected.', 'error')
        return redirect(url_for('job_detail', job_id=job_id))
    
    file = request.files['resume']
    if file.filename == '':
        flash('No file selected.', 'error')
        return redirect(url_for('job_detail', job_id=job_id))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        title = request.form.get('resume_title', filename)
        
        # Save file
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Create resume record
        resume = Resume(
            filename=filename,
            title=title,
            user_id=current_user.id
        )
        
        try:
            db.session.add(resume)
            db.session.flush()  # To get the resume ID
            
            # Create a match with a placeholder score
            # In a real application, this would be calculated by AI/ML processing
            import random
            score = round(random.uniform(3.0, 9.5), 1)  # Random score for demo
            
            match = Match(
                job_description_id=job_id,
                resume_id=resume.id,
                score=score,
                status='Pending'
            )
            
            db.session.add(match)
            db.session.commit()
            
            flash(f'Resume uploaded and processed! Match score: {score}/10', 'success')
        except Exception as e:
            db.session.rollback()
            logging.error(f"Resume upload error: {e}")
            flash('An error occurred while processing the resume.', 'error')
    else:
        flash('Invalid file type. Please upload a TXT, PDF, DOC, or DOCX file.', 'error')
    
    return redirect(url_for('job_detail', job_id=job_id))

@app.route('/update_match_status/<int:match_id>', methods=['POST'])
@login_required
def update_match_status(match_id):
    match = Match.query.join(JobDescription)\
                      .filter(Match.id == match_id,
                             JobDescription.user_id == current_user.id)\
                      .first_or_404()
    
    status = request.form.get('status')
    if status in ['Accepted', 'Rejected', 'Pending']:
        match.status = status
        try:
            db.session.commit()
            flash(f'Match status updated to {status}.', 'success')
        except Exception as e:
            db.session.rollback()
            logging.error(f"Status update error: {e}")
            flash('An error occurred while updating the status.', 'error')
    else:
        flash('Invalid status.', 'error')
    
    return redirect(url_for('job_detail', job_id=match.job_description_id))

@app.route('/resume/<int:resume_id>')
@login_required
def resume_history(resume_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first_or_404()
    
    # Get all matches for this resume
    matches = Match.query.filter_by(resume_id=resume_id)\
                        .join(JobDescription)\
                        .order_by(Match.created_at.desc())\
                        .all()
    
    return render_template('resume_history.html', resume=resume, matches=matches)

@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500
