"""Main FastAPI application for the Assessment Platform."""

import os
import logging
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .models import (
    ConfigResponse, IndexStatusResponse, UploadRequest,
    GenerateTestResponse, SubmitAnswersRequest, GradingResponse,
    ErrorResponse, FileInfo
)
from .gemini_service import get_gemini_service
from .drive_service import get_drive_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger.info("Starting Assessment Platform...")
    yield
    # Cleanup on shutdown
    logger.info("Shutting down Assessment Platform...")
    try:
        gemini_service = get_gemini_service()
        gemini_service.cleanup()
    except Exception as e:
        logger.error(f"Error during cleanup: {e}")


app = FastAPI(
    title=settings.app_title,
    description="AI-powered assessment platform using Gemini File Search",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store for current test session
current_test = {
    "questions": None,
    "generated_at": None
}


@app.get("/")
async def serve_frontend():
    """Serve the frontend HTML."""
    frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html")
    if os.path.exists(frontend_path):
        return FileResponse(frontend_path)
    return {"message": "Welcome to idesignmylife Assessment Platform", "api_docs": "/docs"}


@app.get("/api/config", response_model=ConfigResponse)
async def get_config():
    """Get the test configuration from environment."""
    return ConfigResponse(
        app_title=settings.app_title,
        num_questions=settings.num_questions,
        time_limit_minutes=settings.time_limit_minutes,
        test_difficulty=settings.test_difficulty,
        mcq_ratio=settings.mcq_ratio
    )


@app.get("/api/index/status", response_model=IndexStatusResponse)
async def get_index_status():
    """Get the current indexing status."""
    gemini_service = get_gemini_service()
    
    files = [
        FileInfo(name=f, indexed_at=datetime.now())
        for f in gemini_service.indexed_files
    ]
    
    return IndexStatusResponse(
        status="ready" if gemini_service.file_search_store else "not_initialized",
        files_indexed=len(gemini_service.indexed_files),
        files=files,
        message="Ready for test generation" if gemini_service.indexed_files else "No files indexed yet"
    )


@app.post("/api/index/drive")
async def index_from_drive():
    """Index files from configured Google Drive folder."""
    if not settings.google_drive_folder_id:
        raise HTTPException(
            status_code=400,
            detail="GOOGLE_DRIVE_FOLDER_ID not configured in environment"
        )
    
    try:
        drive_service = get_drive_service()
        gemini_service = get_gemini_service()
        
        # Create file search store
        gemini_service.create_file_search_store("assessment-drive-store")
        
        # List files from Drive
        files = drive_service.list_files(
            settings.google_drive_folder_id,
            recursive=settings.scan_subfolders
        )
        
        if not files:
            raise HTTPException(
                status_code=404,
                detail="No supported files found in the specified Drive folder"
            )
        
        indexed_count = 0
        for file_info in files:
            content = drive_service.download_file_content(
                file_info['id'],
                file_info['mimeType']
            )
            if content:
                success = gemini_service.upload_content_directly(
                    content,
                    file_info['name']
                )
                if success:
                    indexed_count += 1
        
        return {
            "status": "success",
            "files_found": len(files),
            "files_indexed": indexed_count,
            "message": f"Successfully indexed {indexed_count} files from Google Drive"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error indexing from Drive: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/index/upload")
async def upload_transcript(request: UploadRequest):
    """Upload transcript content directly for indexing."""
    try:
        gemini_service = get_gemini_service()
        
        # Create store if not exists
        if not gemini_service.file_search_store:
            gemini_service.create_file_search_store("assessment-upload-store")
        
        success = gemini_service.upload_content_directly(
            request.content,
            request.filename
        )
        
        if success:
            return {
                "status": "success",
                "filename": request.filename,
                "message": "Transcript indexed successfully"
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to index transcript content"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading transcript: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/test/generate", response_model=GenerateTestResponse)
async def generate_test():
    """Generate a new test based on indexed content."""
    global current_test
    
    try:
        gemini_service = get_gemini_service()
        
        if not gemini_service.indexed_files:
            raise HTTPException(
                status_code=400,
                detail="No content indexed. Please upload transcripts first."
            )
        
        result = gemini_service.generate_test(
            num_questions=settings.num_questions,
            difficulty=settings.test_difficulty,
            mcq_ratio=settings.mcq_ratio
        )
        
        current_test["questions"] = result.get("questions", [])
        current_test["generated_at"] = datetime.now()
        
        return GenerateTestResponse(
            questions=current_test["questions"],
            generated_at=current_test["generated_at"],
            config=ConfigResponse(
                app_title=settings.app_title,
                num_questions=settings.num_questions,
                time_limit_minutes=settings.time_limit_minutes,
                test_difficulty=settings.test_difficulty,
                mcq_ratio=settings.mcq_ratio
            )
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating test: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/test/submit", response_model=GradingResponse)
async def submit_test(request: SubmitAnswersRequest):
    """Submit test answers for grading."""
    try:
        gemini_service = get_gemini_service()
        
        if not gemini_service.indexed_files:
            raise HTTPException(
                status_code=400,
                detail="No content indexed for grading context."
            )
        
        result = gemini_service.grade_answers(
            questions=request.questions,
            user_answers=request.answers
        )
        
        return GradingResponse(
            total_score=result.get("total_score", 0),
            max_score=result.get("max_score", 100),
            percentage=result.get("percentage", 0),
            strengths=result.get("strengths", []),
            weaknesses=result.get("weaknesses", []),
            question_results=result.get("question_results", []),
            overall_feedback=result.get("overall_feedback", ""),
            graded_at=datetime.now()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error grading test: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/reset")
async def reset_session():
    """Reset the current session and clean up resources."""
    global current_test
    
    try:
        gemini_service = get_gemini_service()
        gemini_service.cleanup()
        
        current_test = {
            "questions": None,
            "generated_at": None
        }
        
        return {"status": "success", "message": "Session reset successfully"}
        
    except Exception as e:
        logger.error(f"Error resetting session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )


# Mount static files for frontend
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
