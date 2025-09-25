from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import os

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    books = db.relationship('Book', backref='owner', lazy=True)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100))
    description = db.Column(db.Text)
    file_path = db.Column(db.String(500), nullable=False)  # PDF file path
    audio_path = db.Column(db.String(500))  # Generated audio file path
    audio_duration = db.Column(db.Integer)  # Duration in seconds
    cover_image = db.Column(db.String(500))  # Cover image path
    file_size = db.Column(db.Integer)  # PDF file size in bytes
    audio_size = db.Column(db.Integer)  # Audio file size in bytes
    status = db.Column(db.String(20), default='uploaded')  # uploaded, processing, completed, error
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    audio_chunks = db.relationship('AudioChunk', backref='book', lazy=True)

class AudioChunk(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chunk_index = db.Column(db.Integer, nullable=False)
    text_content = db.Column(db.Text, nullable=False)
    audio_path = db.Column(db.String(500))  # Individual chunk audio file
    start_time = db.Column(db.Integer)  # Start time in seconds
    end_time = db.Column(db.Integer)    # End time in seconds
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)

def init_db(app):
    """Initialize the database with the Flask app"""
    db.init_app(app)
    with app.app_context():
        db.create_all()