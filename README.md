# Audible Clone - PDF to Audiobook Converter

A sophisticated web application that transforms PDF documents into high-quality audiobooks using advanced AI voice technology. Features a beautiful, responsive interface inspired by Audible with personal library management, user authentication, and seamless audio streaming.

## 🌟 Features

### Core Functionality
- **High-Quality TTS**: Convert PDFs to audiobooks using ElevenLabs AI voices
- **Smart PDF Processing**: Advanced text extraction with OCR fallback
- **Personal Library**: Organize and manage your audiobook collection
- **Audio Streaming**: Stream audiobooks with custom playback controls
- **User Authentication**: Secure user accounts with session management

### User Experience
- **Audible-Inspired UI**: Clean, modern interface with dark sidebar navigation
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile devices
- **Drag & Drop Upload**: Intuitive file upload with progress feedback
- **Real-time Processing**: Track conversion progress with status indicators
- **Audio Player**: Full-featured player with speed controls, scrubbing, and progress tracking

### Technical Features
- **Multiple TTS Engines**: Primary ElevenLabs API with OpenAI fallback
- **Database Management**: SQLite with SQLAlchemy ORM
- **File Management**: Secure file storage with automatic cleanup
- **Error Handling**: Robust error handling and user feedback
- **Security**: Password hashing, file validation, and CSRF protection

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Tesseract OCR (for PDF text extraction)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd audible-clone
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Tesseract OCR**
   - **Ubuntu/Debian**: `sudo apt-get install tesseract-ocr`
   - **macOS**: `brew install tesseract`
   - **Windows**: Download from [GitHub Tesseract releases](https://github.com/UB-Mannheim/tesseract/wiki)

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

5. **Get API Keys**

   **ElevenLabs API Key (Recommended)**:
   - Visit [ElevenLabs](https://elevenlabs.io/app/profile)
   - Sign up for a free account
   - Navigate to Profile → API Keys
   - Copy your API key to `.env`

   **OpenAI API Key (Optional Fallback)**:
   - Visit [OpenAI Platform](https://platform.openai.com/api-keys)
   - Create an account or sign in
   - Generate a new API key
   - Add to `.env` as `OPENAI_API_KEY`

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Open your browser**
   - Navigate to `http://localhost:5000`
   - Sign up for a new account
   - Start uploading PDFs!

## 📚 Usage Guide

### Creating Your First Audiobook

1. **Sign Up**: Create a free account on the landing page
2. **Upload PDF**: Click "Add Book" in your library or use the upload page
3. **Select Voice**: Choose from multiple high-quality AI voices
4. **Process**: The system will automatically extract text and convert to audio
5. **Listen**: Access your audiobook from the library with full playback controls

### Managing Your Library

- **View All Books**: See all your audiobooks in a grid layout
- **Book Status**: Track processing status (Processing → Completed/Error)
- **Delete Books**: Remove unwanted books and associated files
- **Audio Controls**: Play, pause, seek, and adjust playback speed

### Supported Formats

- **Input**: PDF files up to 100MB
- **Output**: High-quality MP3 audio files
- **Text Processing**: Automatic text extraction with OCR fallback

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `SECRET_KEY` | Flask application secret key | Yes |
| `ELEVENLABS_API_KEY` | ElevenLabs API key for high-quality TTS | Recommended |
| `OPENAI_API_KEY` | OpenAI API key for fallback TTS | Optional |
| `SQLALCHEMY_DATABASE_URI` | Database connection string | Yes |
| `UPLOAD_FOLDER` | Directory for uploaded PDF files | Yes |
| `AUDIO_FOLDER` | Directory for generated audio files | Yes |
| `MAX_CONTENT_LENGTH` | Maximum upload file size (bytes) | Yes |

### Voice Options

The application supports multiple high-quality AI voices:

- **Rachel** (Default): Clear, professional female voice
- **Domi**: Warm, conversational female voice
- **Bella**: Expressive, engaging female voice
- **Antoni**: Professional male voice
- **Arnold**: Deep, authoritative male voice
- **Adam**: Natural, conversational male voice
- **Sam**: Friendly, approachable male voice

### Audio Quality Settings

- **Model**: ElevenLabs v1 (highest quality)
- **Stability**: 0.5 (balanced naturalness)
- **Similarity Boost**: 0.8 (consistent voice characteristics)
- **Style Exaggeration**: 0.0 (natural speech patterns)

## 🏗️ Architecture

### Backend Structure

```
app.py                 # Main Flask application
├── models.py          # Database models (User, Book, AudioChunk)
├── tts_service.py     # Text-to-speech service (ElevenLabs + OpenAI)
├── pdf_service.py     # PDF processing and text extraction
├── requirements.txt   # Python dependencies
└── static/            # Static assets
    ├── css/style.css  # Comprehensive styling
    ├── uploads/       # User uploaded PDFs
    └── audio/         # Generated audiobooks
```

### Key Components

- **Flask-SQLAlchemy**: Database ORM and migrations
- **Flask-Login**: User authentication and session management
- **ElevenLabs SDK**: High-quality text-to-speech synthesis
- **pdfplumber**: Advanced PDF text extraction
- **PyPDF2**: Fallback PDF processing
- **pytesseract**: OCR for scanned documents

### Database Schema

```sql
User
├── id (Primary Key)
├── username
├── email
├── password (hashed)
└── books (relationship)

Book
├── id (Primary Key)
├── title
├── author
├── description
├── file_path (PDF location)
├── audio_path (MP3 location)
├── status (uploaded/processing/completed/error)
├── user_id (Foreign Key)
└── audio_chunks (relationship)

AudioChunk
├── id (Primary Key)
├── chunk_index
├── text_content
├── audio_path
├── start_time
├── end_time
└── book_id (Foreign Key)
```

## 🎨 User Interface

### Design Philosophy

- **Audible-Inspired**: Clean, professional design language
- **Dark Sidebar**: Easy navigation with clear visual hierarchy
- **Card-Based Layout**: Modern grid system for content organization
- **Responsive First**: Optimized for all screen sizes
- **Accessibility**: WCAG compliant with keyboard navigation

### Color Scheme

- **Primary Blue**: `#0073bb` (Audible's signature color)
- **Dark Background**: `#1e1e2f` (Sidebar and headers)
- **Accent Orange**: `#ff6b35` (Highlights and branding)
- **Neutral Grays**: Various shades for text and backgrounds

### Key UI Components

- **Landing Page**: Hero section with feature highlights
- **Authentication**: Split-screen login/register with benefits
- **Library Grid**: Card-based layout with hover effects
- **Audio Player**: Full-featured controls with progress tracking
- **Upload Interface**: Drag-and-drop with real-time feedback

## 🔒 Security Features

- **Password Hashing**: bcrypt with salt for secure storage
- **File Validation**: Strict PDF-only uploads with size limits
- **CSRF Protection**: Built-in Flask-WTF protection
- **Session Management**: Secure cookie-based sessions
- **Input Sanitization**: All user inputs validated and sanitized
- **File Cleanup**: Automatic deletion of temporary files

## 🚀 Deployment

### Production Deployment

1. **Environment Setup**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-production-secret-key
   ```

2. **Gunicorn Configuration**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

3. **Nginx Reverse Proxy** (Recommended)
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }

       location /static/ {
           alias /path/to/your/app/static/;
       }
   }
   ```

4. **Systemd Service** (Linux)
   ```ini
   [Unit]
   Description=Audible Clone Application
   After=network.target

   [Service]
   User=www-data
   Group=www-data
   WorkingDirectory=/path/to/your/app
   Environment="PATH=/path/to/your/venv/bin"
   ExecStart=/path/to/your/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 app:app

   [Install]
   WantedBy=multi-user.target
   ```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN mkdir -p static/uploads static/audio

EXPOSE 5000
CMD ["python", "app.py"]
```

## 🔧 Troubleshooting

### Common Issues

**"TTS generation failed"**
- Check your API keys in `.env`
- Verify your ElevenLabs/OpenAI account has credits
- Ensure stable internet connection

**"PDF contains no extractable text"**
- Try enabling OCR in settings
- Check if PDF is image-based (scanned)
- Verify Tesseract installation

**"Audio not available"**
- Wait for processing to complete
- Check file permissions in static/audio
- Verify disk space availability

### Performance Optimization

- **Chunk Size**: Adjust text chunk size for faster processing
- **Voice Settings**: Modify stability/similarity for quality vs speed
- **Database**: Consider PostgreSQL for production scale
- **Caching**: Add Redis for session and file caching

## 📄 API Reference

### Authentication Endpoints

- `POST /login` - User login
- `POST /register` - User registration
- `POST /logout` - User logout

### Library Endpoints

- `GET /library` - User's audiobook library
- `POST /upload` - Upload and process PDF
- `GET /book/<id>` - Book details and player
- `GET /audio/<id>` - Stream audiobook audio
- `DELETE /book/<id>` - Delete book and files

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### Development Guidelines

- Follow PEP 8 style guidelines
- Add docstrings to new functions
- Test thoroughly before submitting
- Update documentation for new features

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **ElevenLabs** for their exceptional AI voice synthesis
- **OpenAI** for their reliable TTS fallback
- **Flask** community for the excellent web framework
- **Audible** for design inspiration
- **Contributors** to all open-source dependencies

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the documentation

---

**Happy listening! 🎧📚**