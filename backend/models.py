"""Pydantic models for API requests and responses."""

from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime


class ConfigResponse(BaseModel):
    """Response model for test configuration."""
    app_title: str
    num_questions: int
    time_limit_minutes: int
    test_difficulty: str
    mcq_ratio: float


class FileInfo(BaseModel):
    """Information about an indexed file."""
    name: str
    indexed_at: datetime


class IndexStatusResponse(BaseModel):
    """Response model for indexing status."""
    status: str
    files_indexed: int
    files: list[FileInfo] = []
    message: Optional[str] = None


class UploadRequest(BaseModel):
    """Request model for uploading transcript content."""
    content: str = Field(..., min_length=100, description="Transcript content to index")
    filename: str = Field(default="transcript.txt", description="Display name for the file")


class GenerateTestResponse(BaseModel):
    """Response model for generated test."""
    questions: list
    generated_at: datetime
    config: ConfigResponse


class Question(BaseModel):
    """Model for a test question."""
    id: int
    type: Literal["mcq", "subjective"]
    question: str
    options: Optional[list[str]] = None
    correct_answer: Optional[str] = None
    expected_answer: Optional[str] = None
    topic: Optional[str] = None
    max_length: Optional[int] = None


class SubmitAnswersRequest(BaseModel):
    """Request model for submitting test answers."""
    answers: dict[str, str] = Field(..., description="Dict of question_id: answer")
    questions: list[dict] = Field(..., description="Original questions for grading context")


class QuestionResult(BaseModel):
    """Result for a single question."""
    id: int
    type: str
    correct: bool
    score: float
    max_score: float
    feedback: str


class GradingResponse(BaseModel):
    """Response model for grading results."""
    total_score: float
    max_score: float
    percentage: float
    strengths: list[str]
    weaknesses: list[str]
    question_results: list[QuestionResult]
    overall_feedback: str
    graded_at: datetime


class ErrorResponse(BaseModel):
    """Standard error response."""
    error: str
    detail: Optional[str] = None
