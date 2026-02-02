/**
 * idesignmylife Assessment Platform - Frontend JavaScript
 */

// State Management
const state = {
    config: null,
    questions: [],
    currentQuestion: 0,
    answers: {},
    timeRemaining: 0,
    timerInterval: null,
    isTestActive: false
};

// API Base URL
const API_BASE = '';

// DOM Elements
const elements = {
    loadingScreen: () => document.getElementById('loading-screen'),
    mainApp: () => document.getElementById('main-app'),
    screenHome: () => document.getElementById('screen-home'),
    screenTest: () => document.getElementById('screen-test'),
    screenResults: () => document.getElementById('screen-results'),
    timerDisplay: () => document.getElementById('timer-display'),
    timerText: () => document.getElementById('timer-text')
};

// Initialize Application
document.addEventListener('DOMContentLoaded', async () => {
    try {
        await loadConfig();
        hideLoadingScreen();
    } catch (error) {
        console.error('Failed to initialize:', error);
        showError('Failed to load application configuration');
    }
});

// Load Configuration
async function loadConfig() {
    try {
        const response = await fetch(`${API_BASE}/api/config`);
        state.config = await response.json();
        updateConfigDisplay();
    } catch (error) {
        console.error('Error loading config:', error);
        // Use defaults
        state.config = {
            app_title: 'idesignmylife',
            num_questions: 15,
            time_limit_minutes: 20,
            test_difficulty: 'mix',
            mcq_ratio: 0.6
        };
        updateConfigDisplay();
    }
}

// Update Config Display
function updateConfigDisplay() {
    document.getElementById('app-title').textContent = state.config.app_title || 'idesignmylife';
    document.getElementById('stat-questions').textContent = state.config.num_questions;
    document.getElementById('stat-time').textContent = state.config.time_limit_minutes;
    document.getElementById('stat-difficulty').textContent = state.config.test_difficulty;
    document.title = state.config.app_title + ' - Assessment Platform';
}

// Hide Loading Screen
function hideLoadingScreen() {
    const loading = elements.loadingScreen();
    const main = elements.mainApp();
    
    loading.style.opacity = '0';
    loading.style.transition = 'opacity 0.5s ease';
    
    setTimeout(() => {
        loading.classList.add('hidden');
        main.classList.remove('hidden');
    }, 500);
}

// Show/Hide Screens
function showScreen(screenName) {
    ['screen-home', 'screen-test', 'screen-results'].forEach(id => {
        document.getElementById(id).classList.add('hidden');
    });
    document.getElementById(`screen-${screenName}`).classList.remove('hidden');
}

// Show Loading State
function showLoading(message) {
    document.getElementById('upload-section').classList.add('hidden');
    document.getElementById('status-section').classList.add('hidden');
    document.getElementById('start-section').classList.add('hidden');
    document.getElementById('loading-state').classList.remove('hidden');
    document.getElementById('loading-text').textContent = message;
}

// Hide Loading State
function hideLoading() {
    document.getElementById('loading-state').classList.add('hidden');
    document.getElementById('upload-section').classList.remove('hidden');
}

// Show Status
function showStatus(title, message, isSuccess = true) {
    const section = document.getElementById('status-section');
    const titleEl = document.getElementById('status-title');
    const messageEl = document.getElementById('status-message');
    
    titleEl.textContent = title;
    messageEl.textContent = message;
    
    section.classList.remove('hidden', 'bg-green-50', 'border-green-200', 'bg-red-50', 'border-red-200');
    
    if (isSuccess) {
        section.classList.add('bg-green-50', 'border-green-200');
        titleEl.classList.remove('text-red-800');
        titleEl.classList.add('text-green-800');
        messageEl.classList.remove('text-red-600');
        messageEl.classList.add('text-green-600');
    } else {
        section.classList.add('bg-red-50', 'border-red-200');
        titleEl.classList.remove('text-green-800');
        titleEl.classList.add('text-red-800');
        messageEl.classList.remove('text-green-600');
        messageEl.classList.add('text-red-600');
    }
    
    if (isSuccess) {
        document.getElementById('start-section').classList.remove('hidden');
    }
}

// Upload Transcript
async function uploadTranscript() {
    const content = document.getElementById('transcript-content').value.trim();
    
    if (!content || content.length < 100) {
        alert('Please enter at least 100 characters of transcript content.');
        return;
    }
    
    showLoading('Indexing transcript with AI...');
    
    try {
        const response = await fetch(`${API_BASE}/api/index/upload`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                content: content,
                filename: 'uploaded_transcript.txt'
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }
        
        const result = await response.json();
        hideLoading();
        showStatus('Content Indexed Successfully', result.message);
        
    } catch (error) {
        console.error('Upload error:', error);
        hideLoading();
        showStatus('Upload Failed', error.message, false);
    }
}

// Load from Google Drive
async function loadFromDrive() {
    showLoading('Scanning Google Drive folder...');
    
    try {
        const response = await fetch(`${API_BASE}/api/index/drive`, {
            method: 'POST'
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to load from Drive');
        }
        
        const result = await response.json();
        hideLoading();
        showStatus(
            'Drive Content Indexed',
            `Found ${result.files_found} files, indexed ${result.files_indexed} successfully`
        );
        
    } catch (error) {
        console.error('Drive loading error:', error);
        hideLoading();
        showStatus('Drive Loading Failed', error.message, false);
    }
}

// Generate Test
async function generateTest() {
    const btn = document.getElementById('start-test-btn');
    const originalText = btn.innerHTML;
    
    btn.disabled = true;
    btn.innerHTML = `
        <span class="flex items-center">
            <svg class="w-5 h-5 mr-2 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            Generating Test...
        </span>
    `;
    
    try {
        const response = await fetch(`${API_BASE}/api/test/generate`, {
            method: 'POST'
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to generate test');
        }
        
        const result = await response.json();
        state.questions = result.questions;
        state.currentQuestion = 0;
        state.answers = {};
        state.timeRemaining = state.config.time_limit_minutes * 60;
        
        // Start the test
        startTest();
        
    } catch (error) {
        console.error('Test generation error:', error);
        alert('Failed to generate test: ' + error.message);
        btn.disabled = false;
        btn.innerHTML = originalText;
    }
}

// Start Test
function startTest() {
    state.isTestActive = true;
    showScreen('test');
    elements.timerDisplay().classList.remove('hidden');
    
    // Initialize question navigator
    initQuestionNavigator();
    
    // Display first question
    displayQuestion(0);
    
    // Start timer
    startTimer();
}

// Initialize Question Navigator
function initQuestionNavigator() {
    const navigator = document.getElementById('question-navigator');
    navigator.innerHTML = '';
    
    state.questions.forEach((q, index) => {
        const btn = document.createElement('button');
        btn.id = `nav-btn-${index}`;
        btn.className = 'w-10 h-10 rounded-lg font-medium text-sm transition-all ' + 
                       (index === 0 ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200');
        btn.textContent = index + 1;
        btn.onclick = () => goToQuestion(index);
        navigator.appendChild(btn);
    });
}

// Display Question
function displayQuestion(index) {
    const question = state.questions[index];
    state.currentQuestion = index;
    
    // Update progress
    const progress = ((index + 1) / state.questions.length) * 100;
    document.getElementById('progress-bar').style.width = `${progress}%`;
    document.getElementById('progress-text').textContent = `Question ${index + 1} of ${state.questions.length}`;
    
    // Update question card
    document.getElementById('question-type-badge').textContent = question.type === 'mcq' ? 'Multiple Choice' : 'Short Answer';
    document.getElementById('question-topic').textContent = question.topic ? `Topic: ${question.topic}` : '';
    document.getElementById('question-text').textContent = question.question;
    
    // Show appropriate input type
    if (question.type === 'mcq') {
        document.getElementById('mcq-options').classList.remove('hidden');
        document.getElementById('subjective-input').classList.add('hidden');
        renderMCQOptions(question, index);
    } else {
        document.getElementById('mcq-options').classList.add('hidden');
        document.getElementById('subjective-input').classList.remove('hidden');
        renderSubjectiveInput(question, index);
    }
    
    // Update navigation buttons
    updateNavigationButtons(index);
    
    // Update navigator
    updateQuestionNavigator(index);
}

// Render MCQ Options
function renderMCQOptions(question, qIndex) {
    const container = document.getElementById('mcq-options');
    container.innerHTML = '';
    
    const selectedAnswer = state.answers[question.id];
    
    question.options.forEach((option, optIndex) => {
        const optionEl = document.createElement('div');
        const isSelected = selectedAnswer === option;
        
        optionEl.className = `option-card p-4 border-2 rounded-xl cursor-pointer transition-all ${
            isSelected ? 'border-primary-500 bg-primary-50 selected' : 'border-gray-200 hover:border-primary-300'
        }`;
        
        optionEl.innerHTML = `
            <div class="flex items-center">
                <div class="w-8 h-8 rounded-full flex items-center justify-center mr-3 ${
                    isSelected ? 'bg-primary-500 text-white' : 'bg-gray-100 text-gray-600'
                } font-medium">
                    ${String.fromCharCode(65 + optIndex)}
                </div>
                <span class="text-gray-700">${option}</span>
            </div>
        `;
        
        optionEl.onclick = () => selectMCQOption(question.id, option);
        container.appendChild(optionEl);
    });
}

// Select MCQ Option
function selectMCQOption(questionId, option) {
    state.answers[questionId] = option;
    displayQuestion(state.currentQuestion);
}

// Render Subjective Input
function renderSubjectiveInput(question, qIndex) {
    const textarea = document.getElementById('subjective-answer');
    const maxChars = question.max_length || 300;
    
    document.getElementById('max-chars').textContent = maxChars;
    textarea.maxLength = maxChars;
    textarea.value = state.answers[question.id] || '';
    
    updateCharCount();
    
    textarea.oninput = () => {
        state.answers[question.id] = textarea.value;
        updateCharCount();
    };
}

// Update Character Count
function updateCharCount() {
    const textarea = document.getElementById('subjective-answer');
    document.getElementById('char-count').textContent = textarea.value.length;
}

// Update Navigation Buttons
function updateNavigationButtons(index) {
    const prevBtn = document.getElementById('prev-btn');
    const nextBtn = document.getElementById('next-btn');
    const submitBtn = document.getElementById('submit-btn');
    
    prevBtn.disabled = index === 0;
    
    if (index === state.questions.length - 1) {
        nextBtn.classList.add('hidden');
        submitBtn.classList.remove('hidden');
    } else {
        nextBtn.classList.remove('hidden');
        submitBtn.classList.add('hidden');
    }
}

// Update Question Navigator
function updateQuestionNavigator(currentIndex) {
    state.questions.forEach((q, index) => {
        const btn = document.getElementById(`nav-btn-${index}`);
        const isAnswered = state.answers[q.id] !== undefined && state.answers[q.id] !== '';
        const isCurrent = index === currentIndex;
        
        btn.className = 'w-10 h-10 rounded-lg font-medium text-sm transition-all ';
        
        if (isCurrent) {
            btn.className += 'bg-primary-600 text-white ring-2 ring-primary-300 ring-offset-2';
        } else if (isAnswered) {
            btn.className += 'bg-green-500 text-white';
        } else {
            btn.className += 'bg-gray-100 text-gray-600 hover:bg-gray-200';
        }
    });
}

// Navigation Functions
function nextQuestion() {
    if (state.currentQuestion < state.questions.length - 1) {
        displayQuestion(state.currentQuestion + 1);
    }
}

function prevQuestion() {
    if (state.currentQuestion > 0) {
        displayQuestion(state.currentQuestion - 1);
    }
}

function goToQuestion(index) {
    displayQuestion(index);
}

// Timer Functions
function startTimer() {
    updateTimerDisplay();
    
    state.timerInterval = setInterval(() => {
        state.timeRemaining--;
        updateTimerDisplay();
        
        if (state.timeRemaining <= 0) {
            clearInterval(state.timerInterval);
            autoSubmitTest();
        }
        
        // Warning at 1 minute
        if (state.timeRemaining === 60) {
            elements.timerDisplay().classList.add('animate-pulse');
        }
    }, 1000);
}

function updateTimerDisplay() {
    const minutes = Math.floor(state.timeRemaining / 60);
    const seconds = state.timeRemaining % 60;
    elements.timerText().textContent = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    
    // Change color when low on time
    if (state.timeRemaining <= 60) {
        elements.timerDisplay().classList.remove('bg-red-50', 'text-red-600');
        elements.timerDisplay().classList.add('bg-red-500', 'text-white');
    }
}

function stopTimer() {
    if (state.timerInterval) {
        clearInterval(state.timerInterval);
        state.timerInterval = null;
    }
}

// Auto Submit on Timer End
function autoSubmitTest() {
    alert('Time is up! Your test will be submitted automatically.');
    submitTest();
}

// Submit Test
async function submitTest() {
    const unanswered = state.questions.filter(q => !state.answers[q.id]).length;
    
    if (unanswered > 0) {
        const proceed = confirm(`You have ${unanswered} unanswered question(s). Do you want to submit anyway?`);
        if (!proceed) return;
    }
    
    stopTimer();
    state.isTestActive = false;
    elements.timerDisplay().classList.add('hidden');
    
    // Show loading
    showScreen('results');
    document.getElementById('screen-results').innerHTML = `
        <div class="flex items-center justify-center min-h-[60vh]">
            <div class="text-center">
                <div class="w-16 h-16 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin mx-auto mb-4"></div>
                <p class="text-gray-600 font-medium">Grading your answers with AI...</p>
                <p class="text-sm text-gray-400 mt-2">This may take a moment</p>
            </div>
        </div>
    `;
    
    try {
        // Convert answers to string keys
        const answersForSubmit = {};
        Object.keys(state.answers).forEach(key => {
            answersForSubmit[String(key)] = state.answers[key];
        });
        
        const response = await fetch(`${API_BASE}/api/test/submit`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                answers: answersForSubmit,
                questions: state.questions
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to grade test');
        }
        
        const results = await response.json();
        displayResults(results);
        
    } catch (error) {
        console.error('Grading error:', error);
        document.getElementById('screen-results').innerHTML = `
            <div class="max-w-xl mx-auto px-4 py-20 text-center">
                <div class="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
                    <svg class="w-8 h-8 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                    </svg>
                </div>
                <h2 class="text-xl font-bold text-gray-800 mb-2">Grading Failed</h2>
                <p class="text-gray-600 mb-6">${error.message}</p>
                <button onclick="resetSession()" class="px-6 py-3 bg-primary-600 text-white rounded-xl font-medium hover:bg-primary-700 transition-colors">
                    Try Again
                </button>
            </div>
        `;
    }
}

// Display Results
function displayResults(results) {
    showScreen('results');
    
    // Reconstruct results screen
    document.getElementById('screen-results').innerHTML = `
        <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
            <!-- Score Card -->
            <div class="bg-white rounded-2xl shadow-xl p-8 mb-8 text-center animate-fade-in">
                <h1 class="text-2xl font-bold text-gray-800 mb-6">Assessment Complete!</h1>
                
                <div class="relative inline-flex items-center justify-center mb-6">
                    <svg class="progress-ring w-48 h-48">
                        <circle class="text-gray-200" stroke-width="12" stroke="currentColor" fill="transparent" r="86" cx="96" cy="96"/>
                        <circle id="score-circle" class="progress-ring__circle text-primary-600" stroke-width="12" stroke="currentColor" fill="transparent" r="86" cx="96" cy="96" stroke-linecap="round" stroke-dasharray="540.35" stroke-dashoffset="540.35"/>
                    </svg>
                    <div class="absolute text-center">
                        <span id="score-percentage" class="text-5xl font-bold gradient-text">0</span>
                        <span class="text-2xl font-bold text-gray-400">%</span>
                        <p class="text-sm text-gray-500 mt-1" id="score-detail">${results.total_score} / ${results.max_score}</p>
                    </div>
                </div>
                
                <p id="overall-feedback" class="text-gray-600 max-w-xl mx-auto">${results.overall_feedback}</p>
            </div>

            <!-- Strengths & Weaknesses -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                <div class="bg-white rounded-xl shadow p-6 animate-slide-up" style="animation-delay: 0.1s">
                    <div class="flex items-center mb-4">
                        <div class="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center mr-3">
                            <svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                            </svg>
                        </div>
                        <h3 class="text-lg font-semibold text-gray-800">You Nailed It!</h3>
                    </div>
                    <ul id="strengths-list" class="space-y-2 text-gray-600">
                        ${results.strengths.map(s => `<li class="flex items-start"><span class="text-green-500 mr-2">✓</span>${s}</li>`).join('')}
                    </ul>
                </div>

                <div class="bg-white rounded-xl shadow p-6 animate-slide-up" style="animation-delay: 0.2s">
                    <div class="flex items-center mb-4">
                        <div class="w-10 h-10 bg-orange-100 rounded-full flex items-center justify-center mr-3">
                            <svg class="w-6 h-6 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path>
                            </svg>
                        </div>
                        <h3 class="text-lg font-semibold text-gray-800">Needs Review</h3>
                    </div>
                    <ul id="weaknesses-list" class="space-y-2 text-gray-600">
                        ${results.weaknesses.map(w => `<li class="flex items-start"><span class="text-orange-500 mr-2">!</span>${w}</li>`).join('')}
                    </ul>
                </div>
            </div>

            <!-- Detailed Results -->
            <div class="bg-white rounded-xl shadow animate-slide-up" style="animation-delay: 0.3s">
                <div class="p-6 border-b border-gray-100">
                    <h3 class="text-lg font-semibold text-gray-800">Detailed Feedback</h3>
                </div>
                <div id="detailed-results" class="divide-y divide-gray-100">
                    ${results.question_results.map((qr, index) => `
                        <details class="group">
                            <summary class="p-4 cursor-pointer hover:bg-gray-50 transition-colors flex items-center justify-between">
                                <div class="flex items-center">
                                    <div class="w-8 h-8 rounded-full flex items-center justify-center mr-3 ${qr.correct ? 'bg-green-100 text-green-600' : 'bg-red-100 text-red-600'}">
                                        ${qr.correct ? '✓' : '✗'}
                                    </div>
                                    <span class="font-medium text-gray-800">Question ${index + 1}</span>
                                    <span class="ml-2 text-sm px-2 py-0.5 rounded ${qr.type === 'mcq' ? 'bg-blue-100 text-blue-700' : 'bg-purple-100 text-purple-700'}">${qr.type === 'mcq' ? 'MCQ' : 'Subjective'}</span>
                                </div>
                                <div class="flex items-center">
                                    <span class="text-sm font-medium ${qr.correct ? 'text-green-600' : 'text-red-600'}">${qr.score}/${qr.max_score}</span>
                                    <svg class="w-5 h-5 ml-2 text-gray-400 group-open:rotate-180 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                                    </svg>
                                </div>
                            </summary>
                            <div class="px-4 pb-4 text-gray-600">
                                <div class="ml-11 p-4 bg-gray-50 rounded-lg">
                                    <p class="text-sm"><strong>Your Answer:</strong> ${state.answers[state.questions[index]?.id] || 'Not answered'}</p>
                                    <p class="text-sm mt-2"><strong>AI Feedback:</strong> ${qr.feedback}</p>
                                </div>
                            </div>
                        </details>
                    `).join('')}
                </div>
            </div>

            <!-- Action Buttons -->
            <div class="mt-8 text-center">
                <button onclick="resetSession()" class="px-8 py-3 bg-primary-600 text-white rounded-xl font-semibold hover:bg-primary-700 transition-colors">
                    Take Another Test
                </button>
            </div>
        </div>
    `;
    
    // Animate score circle
    setTimeout(() => {
        const percentage = results.percentage || 0;
        const circle = document.getElementById('score-circle');
        const percentageText = document.getElementById('score-percentage');
        
        if (circle) {
            const offset = 540.35 - (540.35 * percentage / 100);
            circle.style.strokeDashoffset = offset;
            
            // Set color based on score
            if (percentage >= 80) {
                circle.classList.remove('text-primary-600');
                circle.classList.add('text-green-500');
            } else if (percentage >= 60) {
                circle.classList.remove('text-primary-600');
                circle.classList.add('text-yellow-500');
            } else {
                circle.classList.remove('text-primary-600');
                circle.classList.add('text-red-500');
            }
        }
        
        // Animate percentage number
        if (percentageText) {
            animateNumber(percentageText, 0, Math.round(percentage), 1500);
        }
    }, 300);
}

// Animate Number
function animateNumber(element, start, end, duration) {
    const range = end - start;
    const startTime = performance.now();
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const easeProgress = 1 - Math.pow(1 - progress, 3); // Ease out cubic
        
        const current = Math.round(start + range * easeProgress);
        element.textContent = current;
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    requestAnimationFrame(update);
}

// Reset Session
async function resetSession() {
    try {
        await fetch(`${API_BASE}/api/reset`, { method: 'POST' });
    } catch (error) {
        console.error('Reset error:', error);
    }
    
    // Reset state
    state.questions = [];
    state.currentQuestion = 0;
    state.answers = {};
    state.timeRemaining = 0;
    state.isTestActive = false;
    stopTimer();
    
    // Reset UI
    elements.timerDisplay().classList.add('hidden');
    elements.timerDisplay().classList.remove('bg-red-500', 'text-white', 'animate-pulse');
    elements.timerDisplay().classList.add('bg-red-50', 'text-red-600');
    
    document.getElementById('transcript-content').value = '';
    document.getElementById('transcript-input').classList.add('hidden');
    document.getElementById('status-section').classList.add('hidden');
    document.getElementById('start-section').classList.add('hidden');
    document.getElementById('upload-section').classList.remove('hidden');
    
    showScreen('home');
}

// Show Error
function showError(message) {
    alert(message);
}

// Prevent accidental navigation away during test
window.addEventListener('beforeunload', (e) => {
    if (state.isTestActive) {
        e.preventDefault();
        e.returnValue = '';
        return '';
    }
});
