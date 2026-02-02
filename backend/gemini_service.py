"""Gemini AI Service for File Search and Content Generation."""

import os
import json
import time
import logging
from typing import Optional
from google import genai
from google.genai import types
from .config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()


class GeminiService:
    """Service for interacting with Gemini AI and File Search API."""
    
    def __init__(self):
        """Initialize the Gemini client."""
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.file_search_store = None
        self.indexed_files = []
        
    def create_file_search_store(self, display_name: str = "assessment-store") -> str:
        """Create a new file search store for indexing documents."""
        try:
            self.file_search_store = self.client.file_search_stores.create(
                config={'display_name': display_name}
            )
            logger.info(f"Created file search store: {self.file_search_store.name}")
            return self.file_search_store.name
        except Exception as e:
            logger.error(f"Error creating file search store: {e}")
            raise
    
    def upload_and_index_file(self, file_path: str, display_name: str) -> bool:
        """Upload a file to the file search store."""
        if not self.file_search_store:
            self.create_file_search_store()
            
        try:
            operation = self.client.file_search_stores.upload_to_file_search_store(
                file=file_path,
                file_search_store_name=self.file_search_store.name,
                config={
                    'display_name': display_name,
                    'chunking_config': {
                        'white_space_config': {
                            'max_tokens_per_chunk': 500,
                            'max_overlap_tokens': 50
                        }
                    }
                }
            )
            
            # Wait for operation to complete
            while not operation.done:
                time.sleep(2)
                operation = self.client.operations.get(operation)
            
            self.indexed_files.append(display_name)
            logger.info(f"Successfully indexed file: {display_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error indexing file {display_name}: {e}")
            return False
    
    def upload_content_directly(self, content: str, display_name: str) -> bool:
        """Upload content directly by creating a temp file."""
        import tempfile
        
        if not self.file_search_store:
            self.create_file_search_store()
        
        try:
            # Create a temporary file with the content
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
                f.write(content)
                temp_path = f.name
            
            result = self.upload_and_index_file(temp_path, display_name)
            
            # Clean up temp file
            os.unlink(temp_path)
            return result
            
        except Exception as e:
            logger.error(f"Error uploading content: {e}")
            return False
    
    def generate_test(self, num_questions: int, difficulty: str, mcq_ratio: float) -> dict:
        """Generate a test based on indexed content."""
        if not self.file_search_store:
            raise ValueError("No file search store available. Please index content first.")
        
        num_mcq = int(num_questions * mcq_ratio)
        num_subjective = num_questions - num_mcq
        
        prompt = f"""You are an expert examiner creating an assessment based on the provided content.

TASK: Generate exactly {num_questions} questions based on the indexed transcript content.

REQUIREMENTS:
1. Generate exactly {num_mcq} Multiple Choice Questions (MCQs)
2. Generate exactly {num_subjective} Short Answer/Subjective Questions
3. Difficulty level: {difficulty}
4. If the content is in Hinglish (mixed Hindi-English), frame questions in clear English
5. Questions must be directly related to the transcript content

OUTPUT FORMAT: Return ONLY a valid JSON object with this exact structure:
{{
    "questions": [
        {{
            "id": 1,
            "type": "mcq",
            "question": "Question text here?",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct_answer": "Option A",
            "topic": "Brief topic/concept name"
        }},
        {{
            "id": 2,
            "type": "subjective",
            "question": "Question text here?",
            "expected_answer": "Expected answer for grading reference",
            "topic": "Brief topic/concept name",
            "max_length": 300
        }}
    ]
}}

Generate the test now based on the transcript content."""

        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[
                        types.Tool(
                            file_search=types.FileSearch(
                                file_search_store_names=[self.file_search_store.name]
                            )
                        )
                    ]
                )
            )
            
            # Extract JSON from text response (file search doesn't support response_mime_type)
            text = response.text
            logger.info(f"Raw response: {text[:500]}...")
            
            # Try to find JSON in the response
            start = text.find('{')
            end = text.rfind('}') + 1
            if start != -1 and end > start:
                json_str = text[start:end]
                result = json.loads(json_str)
                logger.info(f"Generated test with {len(result.get('questions', []))} questions")
                return result
            else:
                raise ValueError("No JSON found in response")
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse test generation response: {e}")
            logger.error(f"Response text: {response.text[:1000] if response else 'No response'}")
            raise ValueError(f"Failed to generate valid test format: {e}")
        except Exception as e:
            logger.error(f"Error generating test: {e}")
            raise
    
    def grade_answers(self, questions: list, user_answers: dict) -> dict:
        """Grade user answers against the transcript context."""
        if not self.file_search_store:
            raise ValueError("No file search store available for grading.")
        
        # Prepare the grading prompt
        answers_text = ""
        for q in questions:
            q_id = str(q['id'])
            user_answer = user_answers.get(q_id, "Not answered")
            answers_text += f"""
Question {q_id} ({q['type'].upper()}): {q['question']}
User's Answer: {user_answer}
"""
            if q['type'] == 'mcq':
                answers_text += f"Correct Answer: {q['correct_answer']}\n"
            else:
                answers_text += f"Expected Answer Reference: {q.get('expected_answer', 'N/A')}\n"
        
        prompt = f"""You are a fair and understanding tutor evaluating assessment answers.

CONTEXT: The answers are based on video transcript content which may be in Hindi, Hinglish, or English.

USER'S ANSWERS TO EVALUATE:
{answers_text}

GRADING RULES:
1. MCQ Questions: Grade as CORRECT (1 point) or INCORRECT (0 points) - strict matching
2. Subjective Questions: Grade on a scale of 0-10 based on:
   - Semantic/conceptual accuracy (NOT grammar)
   - If user writes in Hinglish (e.g., "concept sahi hai") and meaning matches transcript facts, give appropriate points
   - Focus on MEANING, not language correctness

OUTPUT FORMAT: Return ONLY a valid JSON object:
{{
    "total_score": 85,
    "max_score": 100,
    "percentage": 85.0,
    "strengths": ["List of concepts/topics the user understood well"],
    "weaknesses": ["List of concepts/topics needing improvement"],
    "question_results": [
        {{
            "id": 1,
            "type": "mcq",
            "correct": true,
            "score": 1,
            "max_score": 1,
            "feedback": "Correct! You understood the concept of..."
        }},
        {{
            "id": 2,
            "type": "subjective",
            "correct": true,
            "score": 8,
            "max_score": 10,
            "feedback": "Good understanding of the topic. The transcript mentioned..."
        }}
    ],
    "overall_feedback": "Detailed overall performance summary"
}}

Grade the answers now based on the transcript context."""

        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[
                        types.Tool(
                            file_search=types.FileSearch(
                                file_search_store_names=[self.file_search_store.name]
                            )
                        )
                    ]
                )
            )
            
            # Extract JSON from text response
            text = response.text
            start = text.find('{')
            end = text.rfind('}') + 1
            if start != -1 and end > start:
                json_str = text[start:end]
                result = json.loads(json_str)
                logger.info(f"Grading complete. Score: {result.get('percentage', 0)}%")
                return result
            else:
                raise ValueError("No JSON found in grading response")
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse grading response: {e}")
            logger.error(f"Response text: {response.text[:1000] if response else 'No response'}")
            raise ValueError(f"Failed to parse grading results: {e}")
        except Exception as e:
            logger.error(f"Error grading answers: {e}")
            raise
    
    def cleanup(self):
        """Clean up the file search store."""
        if self.file_search_store:
            try:
                self.client.file_search_stores.delete(
                    name=self.file_search_store.name,
                    config={'force': True}
                )
                logger.info(f"Deleted file search store: {self.file_search_store.name}")
                self.file_search_store = None
                self.indexed_files = []
            except Exception as e:
                logger.error(f"Error cleaning up file search store: {e}")


# Global service instance
_gemini_service: Optional[GeminiService] = None


def get_gemini_service() -> GeminiService:
    """Get or create the Gemini service instance."""
    global _gemini_service
    if _gemini_service is None:
        _gemini_service = GeminiService()
    return _gemini_service
