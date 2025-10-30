// API base URL
const API_BASE_URL = 'http://localhost:8000/api';

// State management
let currentQuestionBank = null;
let topics = [];
let outcomes = [];

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    loadQuestionBanks();
    setupFormHandlers();
});

// Setup form handlers
function setupFormHandlers() {
    const form = document.getElementById('createQuestionBankForm');
    form.addEventListener('submit', handleFormSubmit);
}

// Tag input handling
function handleTagInput(event, type) {
    if (event.key === 'Enter') {
        event.preventDefault();
        const input = event.target;
        const value = input.value.trim();

        if (value) {
            if (type === 'topics') {
                addTag('topics', value);
                topics.push(value);
            } else if (type === 'outcomes') {
                addTag('outcomes', value);
                outcomes.push(value);
            }
            input.value = '';
        }
    }
}

function addTag(type, value) {
    const container = type === 'topics'
        ? document.getElementById('topicsContainer')
        : document.getElementById('outcomesContainer');

    const input = container.querySelector('input');

    const tag = document.createElement('div');
    tag.className = 'tag';
    tag.innerHTML = `
        ${value}
        <button type="button" onclick="removeTag(this, '${type}', '${value}')">&times;</button>
    `;

    container.insertBefore(tag, input);
}

function removeTag(button, type, value) {
    if (type === 'topics') {
        topics = topics.filter(t => t !== value);
    } else if (type === 'outcomes') {
        outcomes = outcomes.filter(o => o !== value);
    }
    button.parentElement.remove();
}

// Form submission
async function handleFormSubmit(event) {
    event.preventDefault();

    const subjectName = document.getElementById('subjectName').value;
    const subjectDescription = document.getElementById('subjectDescription').value;
    const bloomLevel = document.getElementById('bloomLevel').value;
    const numQuestions = parseInt(document.getElementById('numQuestions').value);

    // Get selected question types
    const questionTypes = Array.from(document.querySelectorAll('.question-type-checkbox:checked'))
        .map(cb => cb.value);

    // Validation
    if (topics.length === 0) {
        alert('Please add at least one topic');
        return;
    }

    if (outcomes.length === 0) {
        alert('Please add at least one learning outcome');
        return;
    }

    if (questionTypes.length === 0) {
        alert('Please select at least one question type');
        return;
    }

    const requestData = {
        subject_name: subjectName,
        subject_description: subjectDescription,
        topics: topics,
        learning_outcomes: outcomes,
        bloom_level: bloomLevel,
        question_types: questionTypes,
        num_questions: numQuestions
    };

    // Disable button and show loading
    const generateBtn = document.getElementById('generateBtn');
    const originalBtnText = generateBtn.innerHTML;
    generateBtn.disabled = true;
    generateBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating...';

    try {
        const response = await fetch(`${API_BASE_URL}/question-banks`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to generate question bank');
        }

        const questionBank = await response.json();

        // Close form and reload list
        closeCreateForm();
        loadQuestionBanks();

        // Show success message
        alert('Question bank generated successfully!');

        // Open the newly created question bank
        viewQuestionBank(questionBank.id);

    } catch (error) {
        console.error('Error:', error);
        alert(`Error generating question bank: ${error.message}`);
    } finally {
        generateBtn.disabled = false;
        generateBtn.innerHTML = originalBtnText;
    }
}

// Load question banks
async function loadQuestionBanks() {
    const loadingIndicator = document.getElementById('loadingIndicator');
    const questionBanksList = document.getElementById('questionBanksList');
    const emptyState = document.getElementById('emptyState');

    loadingIndicator.classList.remove('hidden');
    questionBanksList.innerHTML = '';
    emptyState.classList.add('hidden');

    try {
        const response = await fetch(`${API_BASE_URL}/question-banks`);

        if (!response.ok) {
            throw new Error('Failed to load question banks');
        }

        const questionBanks = await response.json();

        loadingIndicator.classList.add('hidden');

        if (questionBanks.length === 0) {
            emptyState.classList.remove('hidden');
        } else {
            questionBanks.forEach(qb => {
                const card = createQuestionBankCard(qb);
                questionBanksList.appendChild(card);
            });
        }

    } catch (error) {
        console.error('Error:', error);
        loadingIndicator.classList.add('hidden');
        alert('Error loading question banks');
    }
}

// Create question bank card
function createQuestionBankCard(qb) {
    const card = document.createElement('div');
    card.className = 'bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition cursor-pointer';
    card.onclick = () => viewQuestionBank(qb.id);

    const date = new Date(qb.created_at).toLocaleDateString();

    card.innerHTML = `
        <div class="flex items-start justify-between mb-4">
            <div class="flex-1">
                <h3 class="text-xl font-bold text-gray-800 mb-2">${qb.subject_name}</h3>
                <p class="text-gray-600 text-sm line-clamp-2">${qb.subject_description}</p>
            </div>
            <span class="bg-blue-100 text-blue-800 text-xs font-semibold px-2 py-1 rounded ml-2">${qb.bloom_level}</span>
        </div>

        <div class="mb-4">
            <div class="flex flex-wrap gap-1">
                ${qb.topics.slice(0, 3).map(topic =>
                    `<span class="bg-gray-100 text-gray-700 text-xs px-2 py-1 rounded">${topic}</span>`
                ).join('')}
                ${qb.topics.length > 3 ? `<span class="text-xs text-gray-500">+${qb.topics.length - 3} more</span>` : ''}
            </div>
        </div>

        <div class="flex items-center justify-between text-sm text-gray-500 pt-4 border-t">
            <span><i class="fas fa-question-circle"></i> ${qb.question_count} questions</span>
            <span><i class="fas fa-calendar"></i> ${date}</span>
        </div>
    `;

    return card;
}

// View question bank
async function viewQuestionBank(id) {
    const modal = document.getElementById('viewModal');
    const modalTitle = document.getElementById('viewModalTitle');
    const modalContent = document.getElementById('viewModalContent');

    modalContent.innerHTML = '<div class="flex justify-center py-12"><div class="loader"></div></div>';
    modal.classList.add('active');

    try {
        const response = await fetch(`${API_BASE_URL}/question-banks/${id}`);

        if (!response.ok) {
            throw new Error('Failed to load question bank');
        }

        const questionBank = await response.json();
        currentQuestionBank = questionBank;

        modalTitle.textContent = questionBank.subject_name;

        // Render question bank details
        let html = `
            <div class="mb-6 p-4 bg-gray-50 rounded-lg">
                <h3 class="font-semibold text-gray-700 mb-2">Description</h3>
                <p class="text-gray-600">${questionBank.subject_description}</p>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
                <div class="p-4 bg-gray-50 rounded-lg">
                    <h3 class="font-semibold text-gray-700 mb-2">Topics</h3>
                    <div class="flex flex-wrap gap-2">
                        ${questionBank.topics.map(topic =>
                            `<span class="bg-blue-100 text-blue-800 text-sm px-3 py-1 rounded">${topic}</span>`
                        ).join('')}
                    </div>
                </div>

                <div class="p-4 bg-gray-50 rounded-lg">
                    <h3 class="font-semibold text-gray-700 mb-2">Learning Outcomes</h3>
                    <ul class="list-disc list-inside text-sm text-gray-600">
                        ${questionBank.learning_outcomes.map(outcome =>
                            `<li>${outcome}</li>`
                        ).join('')}
                    </ul>
                </div>
            </div>

            <div class="mb-6">
                <h3 class="text-xl font-bold text-gray-800 mb-4">Questions (${questionBank.questions.length})</h3>
                <div class="space-y-4">
        `;

        questionBank.questions.forEach((question, index) => {
            html += renderQuestion(question, index + 1);
        });

        html += '</div></div>';

        modalContent.innerHTML = html;

    } catch (error) {
        console.error('Error:', error);
        modalContent.innerHTML = `<div class="text-red-600 text-center py-12">Error loading question bank</div>`;
    }
}

// Render individual question
function renderQuestion(question, number) {
    let optionsHtml = '';

    if (question.options && question.options.length > 0) {
        optionsHtml = `
            <div class="mt-2 space-y-1">
                ${question.options.map((option, idx) => {
                    const isCorrect = option === question.correct_answer;
                    return `
                        <div class="flex items-center gap-2 p-2 rounded ${isCorrect ? 'bg-green-50' : 'bg-gray-50'}">
                            <span class="font-semibold">${String.fromCharCode(65 + idx)}.</span>
                            <span>${option}</span>
                            ${isCorrect ? '<i class="fas fa-check text-green-600 ml-auto"></i>' : ''}
                        </div>
                    `;
                }).join('')}
            </div>
        `;
    } else if (question.correct_answer) {
        optionsHtml = `
            <div class="mt-2 p-3 bg-green-50 rounded">
                <strong class="text-green-800">Answer:</strong> ${question.correct_answer}
            </div>
        `;
    }

    const explanationHtml = question.explanation ? `
        <div class="mt-2 p-3 bg-blue-50 rounded">
            <strong class="text-blue-800">Explanation:</strong> ${question.explanation}
        </div>
    ` : '';

    return `
        <div class="border rounded-lg p-4 hover:shadow-md transition">
            <div class="flex items-start justify-between mb-3">
                <div class="flex-1">
                    <div class="flex items-center gap-2 mb-2">
                        <span class="bg-gray-200 text-gray-800 text-xs font-semibold px-2 py-1 rounded">Q${number}</span>
                        <span class="bg-purple-100 text-purple-800 text-xs font-semibold px-2 py-1 rounded">${question.question_type}</span>
                        ${question.difficulty ? `<span class="bg-yellow-100 text-yellow-800 text-xs font-semibold px-2 py-1 rounded">${question.difficulty}</span>` : ''}
                        ${question.topic ? `<span class="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">${question.topic}</span>` : ''}
                    </div>
                    <p class="text-gray-800 font-medium">${question.question_text}</p>
                </div>
                <button onclick="deleteQuestion(event, ${question.id})" class="text-red-500 hover:text-red-700 ml-2">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
            ${optionsHtml}
            ${explanationHtml}
        </div>
    `;
}

// Delete question
async function deleteQuestion(event, questionId) {
    event.stopPropagation();

    if (!confirm('Are you sure you want to delete this question?')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/questions/${questionId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            throw new Error('Failed to delete question');
        }

        // Reload the current question bank
        if (currentQuestionBank) {
            viewQuestionBank(currentQuestionBank.id);
        }

    } catch (error) {
        console.error('Error:', error);
        alert('Error deleting question');
    }
}

// Delete question bank
async function deleteQuestionBank() {
    if (!currentQuestionBank) return;

    if (!confirm(`Are you sure you want to delete "${currentQuestionBank.subject_name}" and all its questions?`)) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/question-banks/${currentQuestionBank.id}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            throw new Error('Failed to delete question bank');
        }

        closeViewModal();
        loadQuestionBanks();
        alert('Question bank deleted successfully');

    } catch (error) {
        console.error('Error:', error);
        alert('Error deleting question bank');
    }
}

// Export question bank
function exportQuestionBank() {
    if (!currentQuestionBank) return;

    let content = `# ${currentQuestionBank.subject_name}\n\n`;
    content += `**Description:** ${currentQuestionBank.subject_description}\n\n`;
    content += `**Bloom Level:** ${currentQuestionBank.bloom_level}\n\n`;
    content += `**Topics:** ${currentQuestionBank.topics.join(', ')}\n\n`;
    content += `**Learning Outcomes:**\n${currentQuestionBank.learning_outcomes.map(o => `- ${o}`).join('\n')}\n\n`;
    content += `---\n\n## Questions\n\n`;

    currentQuestionBank.questions.forEach((q, idx) => {
        content += `### Question ${idx + 1}\n\n`;
        content += `**Type:** ${q.question_type}\n\n`;
        if (q.topic) content += `**Topic:** ${q.topic}\n\n`;
        if (q.difficulty) content += `**Difficulty:** ${q.difficulty}\n\n`;
        content += `**Question:** ${q.question_text}\n\n`;

        if (q.options && q.options.length > 0) {
            q.options.forEach((opt, i) => {
                const letter = String.fromCharCode(65 + i);
                const isCorrect = opt === q.correct_answer ? ' ✓' : '';
                content += `${letter}. ${opt}${isCorrect}\n`;
            });
            content += '\n';
        }

        if (q.correct_answer) {
            content += `**Answer:** ${q.correct_answer}\n\n`;
        }

        if (q.explanation) {
            content += `**Explanation:** ${q.explanation}\n\n`;
        }

        content += `---\n\n`;
    });

    // Create download
    const blob = new Blob([content], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${currentQuestionBank.subject_name.replace(/\s+/g, '_')}.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// Modal controls
function showCreateForm() {
    document.getElementById('createModal').classList.add('active');
    // Reset form
    document.getElementById('createQuestionBankForm').reset();
    topics = [];
    outcomes = [];
    document.querySelectorAll('.tag').forEach(tag => tag.remove());
}

function closeCreateForm() {
    document.getElementById('createModal').classList.remove('active');
}

function closeViewModal() {
    document.getElementById('viewModal').classList.remove('active');
    currentQuestionBank = null;
}

// Close modals when clicking outside
window.onclick = function(event) {
    const createModal = document.getElementById('createModal');
    const viewModal = document.getElementById('viewModal');

    if (event.target === createModal) {
        closeCreateForm();
    }
    if (event.target === viewModal) {
        closeViewModal();
    }
}
