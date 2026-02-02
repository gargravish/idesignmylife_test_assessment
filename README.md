# idesignmylife: Assessment Platform

A modern web-based evaluation platform that transforms passive video consumption into active learning. The application uses **Google Gemini File Search API** to automatically generate dynamic, timed Q&A assessments from multilingual video transcripts (Hindi, Hinglish, English).

![Assessment Platform](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green.svg)
![Gemini](https://img.shields.io/badge/Gemini-2.5--Flash-purple.svg)

## Features

- **AI-Powered Test Generation**: Automatically generates MCQ and subjective questions from transcripts
- **Multilingual Support**: Handles Hindi, Hinglish, and English content seamlessly
- **Contextual Grading**: AI grades answers based on semantic meaning, not grammar
- **Google Drive Integration**: Load transcripts directly from Google Drive folders
- **Modern UI**: Beautiful, responsive interface with real-time timer and progress tracking
- **Detailed Feedback**: Get strengths, weaknesses, and per-question analysis

## Tech Stack

- **Backend**: Python FastAPI
- **Frontend**: HTML5, Tailwind CSS, Vanilla JavaScript
- **AI**: Google Gemini 2.5 Flash with File Search API
- **Storage**: Google Drive (source), Gemini File Search Store (RAG)

## Quick Start

### Prerequisites

- Python 3.10+
- Google Cloud account with Gemini API access
- (Optional) Google Cloud Service Account for Drive integration

### Installation

1. **Clone and navigate to the project**:
   ```bash
   cd Sumit_POC
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

5. **Run the application**:
   ```bash
   python run.py
   ```

6. **Open in browser**:
   ```
   http://localhost:8000
   ```

## Configuration

All settings are managed via the `.env` file:

```ini
# --- Google Cloud Config ---
GEMINI_API_KEY="your-api-key"              # Required: Get from Google AI Studio
GOOGLE_APPLICATION_CREDENTIALS="./service_account.json"  # Optional: For Drive

# --- Content Source ---
GOOGLE_DRIVE_FOLDER_ID="your-folder-id"    # Optional: Drive folder to scan
SCAN_SUBFOLDERS="true"                      # Scan subfolders recursively

# --- Test Logic ---
NUM_QUESTIONS=15                            # Number of questions per test
TIME_LIMIT_MINUTES=20                       # Test duration in minutes
TEST_DIFFICULTY="mix"                       # easy, medium, hard, or mix
MCQ_RATIO=0.6                              # 60% MCQ, 40% subjective

# --- Application Settings ---
APP_PORT=8000                              # Server port
DEBUG_MODE="false"                         # Enable debug logging
APP_TITLE="idesignmylife: Assessment Platform"
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serve frontend |
| `/api/config` | GET | Get test configuration |
| `/api/index/status` | GET | Check indexing status |
| `/api/index/upload` | POST | Upload transcript content |
| `/api/index/drive` | POST | Index files from Google Drive |
| `/api/test/generate` | POST | Generate a new test |
| `/api/test/submit` | POST | Submit answers for grading |
| `/api/reset` | POST | Reset the session |

## Usage Flow

### Method 1: Upload Transcript

1. Open the app at `http://localhost:8000`
2. Click "Paste Transcript" and enter your content
3. Click "Upload & Index"
4. Click "Generate & Start Test"
5. Answer questions within the time limit
6. Submit and view your results

### Method 2: Load from Google Drive

1. Configure `GOOGLE_DRIVE_FOLDER_ID` in `.env`
2. Add your service account JSON file
3. Click "Load from Drive" in the app
4. Wait for files to be indexed
5. Start the test

## Gemini File Search API

This project uses the Gemini File Search API for:

- **Document Indexing**: Automatically chunks and embeds transcript content
- **Semantic Search**: Retrieves relevant context for question generation
- **Grounded Responses**: Ensures questions and grading are based on actual content

### How It Works

1. **Upload**: Content is uploaded to a File Search Store
2. **Index**: Gemini automatically chunks and creates embeddings
3. **Generate**: Questions are generated using the indexed content as context
4. **Grade**: Answers are evaluated against the original transcript

## Project Structure

```
Sumit_POC/
├── backend/
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── main.py            # FastAPI application
│   ├── gemini_service.py  # Gemini AI integration
│   ├── drive_service.py   # Google Drive integration
│   └── models.py          # Pydantic models
├── frontend/
│   ├── index.html         # Main HTML template
│   └── app.js             # Frontend JavaScript
├── .env                   # Environment variables
├── .env.example           # Example configuration
├── requirements.txt       # Python dependencies
├── run.py                 # Application entry point
└── README.md              # This file
```

## Screenshots

### Home Screen
- Modern gradient hero section
- Stats display (Questions, Time, Difficulty)
- Upload transcript or load from Drive

### Test Interface
- Clean question cards
- MCQ with visual selection
- Subjective with character counter
- Progress bar and timer

### Results Dashboard
- Animated score circle
- Strengths and weaknesses
- Detailed per-question feedback

## Troubleshooting

### "No content indexed" error
- Ensure you've uploaded a transcript or loaded from Drive
- Check that your GEMINI_API_KEY is valid

### "Failed to load from Drive" error
- Verify GOOGLE_DRIVE_FOLDER_ID is correct
- Ensure service account has read access to the folder
- Check that service_account.json exists

### Slow test generation
- The Gemini API may take 10-30 seconds to process
- Large transcripts take longer to index

## License

MIT License - See LICENSE file for details.

## Acknowledgments

- Google Gemini API team for File Search capabilities
- FastAPI for the excellent web framework
- Tailwind CSS for beautiful styling
