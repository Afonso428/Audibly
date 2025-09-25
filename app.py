import os
import logging
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Book, AudioChunk, init_db
from pdf_service import PDFService
from tts_service import TTSService
import uuid
import json
from datetime import datetime
import tempfile

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///audible_clone.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
app.config['AUDIO_FOLDER'] = os.path.join('static', 'audio')
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'pdf'}

# Initialize extensions
init_db(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Initialize services
pdf_service = PDFService()
tts_service = TTSService()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('library'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('library'))
        flash('Invalid username or password')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return redirect(url_for('register'))

        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/library')
@login_required
def library():
    books = Book.query.filter_by(user_id=current_user.id).all()
    return render_template('library.html', books=books)

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if 'pdf_file' not in request.files:
            flash('No file part')
            return redirect(request.url)

        file = request.files['pdf_file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            try:
                # Save uploaded file
                filename = secure_filename(file.filename)
                upload_dir = app.config['UPLOAD_FOLDER']
                os.makedirs(upload_dir, exist_ok=True)

                file_path = os.path.join(upload_dir, f"{current_user.id}_{filename}")
                file.save(file_path)

                # Extract text and metadata
                extraction_result = pdf_service.extract_text(file_path)
                file_info = pdf_service.get_file_info(file_path)

                # Create book record
                book = Book(
                    title=extraction_result['metadata'].get('title', filename.replace('.pdf', '')),
                    author=extraction_result['metadata'].get('author', 'Unknown'),
                    description=f"Extracted from PDF with {extraction_result['word_count']} words",
                    file_path=file_path,
                    file_size=file_info['size'],
                    user_id=current_user.id,
                    status='processing'
                )

                db.session.add(book)
                db.session.commit()

                # Start background processing
                process_book.delay(book.id)

                flash('Book uploaded successfully and is being processed!')
                return redirect(url_for('library'))

            except Exception as e:
                logger.error(f"Upload error: {str(e)}")
                flash(f'Error processing file: {str(e)}')

    return render_template('upload.html')

@app.route('/book/<int:book_id>')
@login_required
def book_detail(book_id):
    book = Book.query.filter_by(id=book_id, user_id=current_user.id).first_or_404()
    return render_template('book_detail.html', book=book)

@app.route('/audio/<int:book_id>')
@login_required
def serve_audio(book_id):
    book = Book.query.filter_by(id=book_id, user_id=current_user.id).first_or_404()

    if not book.audio_path or not os.path.exists(book.audio_path):
        flash('Audio not available')
        return redirect(url_for('book_detail', book_id=book_id))

    return send_file(book.audio_path, as_attachment=False)

@app.route('/delete_book/<int:book_id>', methods=['POST'])
@login_required
def delete_book(book_id):
    book = Book.query.filter_by(id=book_id, user_id=current_user.id).first_or_404()

    # Delete associated files
    if os.path.exists(book.file_path):
        os.remove(book.file_path)
    if book.audio_path and os.path.exists(book.audio_path):
        os.remove(book.audio_path)
    if book.cover_image and os.path.exists(book.cover_image):
        os.remove(book.cover_image)

    # Delete from database
    db.session.delete(book)
    db.session.commit()

    flash('Book deleted successfully')
    return redirect(url_for('library'))

# Background task for processing books (simplified - in production, use Celery)
def process_book(book_id):
    try:
        book = Book.query.get(book_id)
        if not book:
            return

        # Extract text and split into chunks
        extraction_result = pdf_service.extract_text(book.file_path)
        chunks = pdf_service.split_into_chunks(extraction_result['text'])

        audio_files = []

        # Generate audio for each chunk
        for i, chunk in enumerate(chunks):
            try:
                audio_path = tts_service.text_to_speech(
                    chunk['text'],
                    output_path=os.path.join(app.config['AUDIO_FOLDER'], f"{book.id}_chunk_{i}.mp3")
                )
                audio_files.append(audio_path)

                # Save chunk metadata
                audio_chunk = AudioChunk(
                    chunk_index=i,
                    text_content=chunk['text'],
                    audio_path=audio_path,
                    book_id=book.id
                )
                db.session.add(audio_chunk)

            except Exception as e:
                logger.error(f"Error processing chunk {i}: {str(e)}")
                continue

        # For now, just use the first audio file as the main audio
        # In a production environment, you would combine all audio files
        if audio_files:
            # Use the first chunk as the main audio file for now
            final_audio_path = audio_files[0]
            book.audio_path = final_audio_path

            # Get audio duration (simplified - in production, use proper audio analysis)
            if os.path.exists(final_audio_path):
                book.audio_size = os.path.getsize(final_audio_path)
                # Estimate duration based on text length (rough estimate: 150 words per minute)
                word_count = len(extraction_result['text'].split())
                book.audio_duration = (word_count / 150) * 60  # Convert to seconds
                book.status = 'completed'

                db.session.commit()

        else:
            book.status = 'error'
            db.session.commit()

    except Exception as e:
        logger.error(f"Error processing book {book_id}: {str(e)}")
        book = Book.query.get(book_id)
        if book:
            book.status = 'error'
            db.session.commit()

if __name__ == '__main__':
    # Create required directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['AUDIO_FOLDER'], exist_ok=True)

    # Create database tables
    with app.app_context():
        db.create_all()

    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
