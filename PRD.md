Here is a comprehensive **Product Requirements Document (PRD)** tailored to your specifications.

---

# Product Requirements Document (PRD)

| **Project Name** | **idesignmylife: Assessment Platform** |
| --- | --- |
| **Version** | 1.0 |
| **Status** | Draft |
| **Date** | February 2, 2026 |
| **Target Audience** | Students, Corporate Trainees, Language Learners |

---

## 1. Executive Summary

**idesignmylife** is a web-based evaluation platform designed to transform passive video consumption into active learning. The application automates the ingestion of multilingual video transcripts (Hindi, Hinglish, English) from **Google Drive**, indexes them using the **Google Gemini File API**, and generates dynamic, timed Q&A assessments.

The system features a "Zero-UI Administration" model where all configurations (difficulty, duration, source folder) are managed via a secure `.env` file. Users attempt mixed-format tests (MCQ + Subjective) in a modern frontend. Upon submission, the system utilizes Gemini to grade answers against the specific context of the transcripts, providing deep, actionable feedback and performance metrics.

---

## 2. Problem Statement

* **Manual Effort:** creating quizzes from hours of video content is time-consuming.
* **Language Complexity:** Standard NLP tools struggle to grade "Hinglish" (mixed Hindi-English) or Romanized Hindi, often flagging correct answers as grammatically wrong.
* **Static Feedback:** Traditional quizzes provide "Correct/Incorrect" statuses but lack context on *why* an answer was wrong based on the specific video content.

---

## 3. User Personas

### 3.1. The Learner (End User)

* **Goal:** Test their retention of video content.
* **Needs:** A clean UI, clear questions, and immediate feedback that points them to specific concepts they missed.

### 3.2. The Administrator (System Owner)

* **Goal:** Deploy a test portal for a specific course or training module without building a CMS.
* **Needs:** Control over test parameters (Time, Count, Difficulty) and content source via simple configuration files.

---

## 4. Functional Requirements

### 4.1. Data Ingestion & Storage

* **FR-01 (Drive Auth):** The system must authenticate with Google Drive using a Service Account (`GOOGLE_APPLICATION_CREDENTIALS`).
* **FR-02 (Recursive Scan):** The system must traverse the `DRIVE_FOLDER_ID` and all sub-folders to identify valid transcript files (`.txt`, `.pdf`, `.docx`).
* **FR-03 (Gemini Indexing):** Detected files must be uploaded to the **Gemini File API**.
* **FR-04 (Smart Sync):** *Optimization:* The system should maintain a local hash (or check modification dates) of files to avoid re-uploading unchanged transcripts to Gemini, saving bandwidth and processing time.

### 4.2. Test Generation Engine

* **FR-05 (Dynamic Construction):** The backend must prompt Gemini to generate a test based on the currently indexed files.
* **FR-06 (Question Mix):** The test must contain a mix of:
* **Multiple Choice (MCQ):** 4 options, 1 correct.
* **Short Answer:** Subjective questions requiring 2-3 sentences.


* **FR-07 (Multilingual Logic):** The AI must detect the dominant language of the content.
* If content is **Hinglish**, questions should use standard English terminology to ensure clarity, unless the transcript is purely Hindi.


* **FR-08 (Configuration adherence):** Generation must strictly follow `NUM_QUESTIONS` and `TEST_DIFFICULTY` from the `.env` file.

### 4.3. User Interface (Web Application)

* **FR-09 (Lobby):** A landing page displaying the test configuration (e.g., "20 Minutes | 15 Questions") and a "Start" button.
* **FR-10 (Assessment View):**
* **Sticky Timer:** Counts down from `TIME_LIMIT`. Auto-submits at 00:00.
* **Progress:** Visual indicator (e.g., "Question 4 of 10").
* **Input:** Radio buttons for MCQs; Text Areas for subjective answers.


* **FR-11 (Responsiveness):** UI must be mobile-friendly.

### 4.4. Grading & Analysis Engine

* **FR-12 (Contextual Grading):** The system must send the User's Answers + Original File Context to Gemini for evaluation.
* **FR-13 (Hinglish Handling):** The grading logic must explicitly instruct the AI to **ignore grammatical errors** in Hinglish inputs and focus on **semantic/conceptual accuracy**.
* **FR-14 (Feedback Generation):**
* **Score:** Calculated percentage (MCQs = Binary, Subjective = 0-10 scale).
* **Qualitative Feedback:** A "Report Card" detailing:
* *Strengths:* Concepts the user mastered.
* *Focus Areas:* Concepts the user misunderstood.
* *Correction:* For every wrong answer, explain *what* the transcript actually said.





---

## 5. Technical Architecture

### 5.1. Tech Stack

* **Frontend:** Next.js (React) or Vue.js + Tailwind CSS.
* **Backend:** Python (FastAPI). *Python is chosen for its mature Google GenAI SDK.*
* **AI Model:** Google Gemini 1.5 Pro (via `google-generativeai` library).
* **Storage:** Google Drive (Source), In-Memory/Redis (Session State).

### 5.2. Admin Configuration (`.env`)

The system is controlled entirely by these variables.

```ini
# --- Google Cloud Config ---
GEMINI_API_KEY="AIzaSy..."
GOOGLE_APPLICATION_CREDENTIALS="./service_account.json"

# --- Content Source ---
GOOGLE_DRIVE_FOLDER_ID="1A2b3C..."     # Root folder to scan
SCAN_SUBFOLDERS="true"                 # Boolean

# --- Test Logic ---
NUM_QUESTIONS=15                       # Integer
TIME_LIMIT_MINUTES=20                  # Integer
TEST_DIFFICULTY="mix"                  # Options: easy, medium, hard, mix
MCQ_RATIO=0.6                          # 60% MCQs, 40% Subjective

# --- Application Settings ---
APP_PORT=8000
DEBUG_MODE="false"

```

---

## 6. Prompt Engineering Strategy

To handle the complexity of Hinglish transcripts, the backend will use the following structured prompts:

**1. Test Generation Prompt:**

> "You are an expert examiner. Context: The attached files are video transcripts in Hindi, Hinglish, and English.
> Task: Generate {NUM_QUESTIONS} questions with {TEST_DIFFICULTY} difficulty.
> Format: {MCQ_RATIO} must be Multiple Choice, the rest Short Subjective.
> Style Guide: Even if the text is in Hinglish, frame the *questions* in clear English.
> Output: Return strictly a JSON object."

**2. Grading Prompt:**

> "Act as a fair tutor. Evaluate the user's answers against the attached transcript context.
> **Grading Rules:**
> 1. MCQ: Strict binary grading.
> 2. Subjective: Grade based on **meaning**, not grammar. If the user writes in Hinglish (e.g., 'concept sahi hai'), and it matches the transcript's facts, give full points.
> **Output:** JSON containing Total Score, Strength Summary, Weakness Summary, and per-question feedback."
> 
> 

---

## 7. UI/UX Wireframes

### Screen 1: Home

* **Hero:** "Course Assessment Portal"
* **Stats:** Displaying `TIME_LIMIT` and `NUM_QUESTIONS` fetched from env.
* **Action:** "Load Test" -> (Spinner: "Analyzing Drive Files...") -> "Start".

### Screen 2: Test Interface

* **Header:** Timer (Top Right), Progress Bar (Top).
* **Card:** Question Text.
* *MCQ:* 4 clickable cards.
* *Subjective:* Text area with character count (Limit: 500 chars).


* **Footer:** [Previous] [Next]. (Submit button appears on last question).

### Screen 3: Results Dashboard

* **Score Circle:** Animated SVG ring (e.g., 75%).
* **Feedback Cards:**
* 🟢 **You Nailed It:** List of topics answered correctly.
* 🔴 **Needs Review:** List of topics answered incorrectly.


* **Deep Dive:** Accordion list. Expanding a question shows:
* *Your Answer*
* *AI Analysis* (e.g., "You mentioned X, but the speaker specifically said Y in the context of Z.")



---

## 8. Non-Functional Requirements

* **Performance:** Test generation should initiate within 15 seconds.
* **Scalability:** Must support processing of large transcript files (up to 2M tokens) using Gemini's context caching.
* **Security:** API keys and Service Account credentials must never be exposed to the client-side code.
* **Reliability:** System must handle "Safety Ratings" from Gemini gracefully (e.g., if a transcript contains sensitive content, the model might block it; handle this error).