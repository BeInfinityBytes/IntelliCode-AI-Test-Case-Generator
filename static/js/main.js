// AI Test Case Generator - Frontend JavaScript

const API_BASE = '/api';

// DOM Elements
const form = document.getElementById('generationForm');
const requirementInput = document.getElementById('requirement');
const codeSnippetInput = document.getElementById('codeSnippet');
const contextInput = document.getElementById('context');
const frameworkSelect = document.getElementById('framework');
const generateBtn = document.getElementById('generateBtn');
const loadExampleBtn = document.getElementById('loadExample');

const inputSection = document.querySelector('.input-section');
const resultsSection = document.querySelector('.results-section');
const resultsContent = document.getElementById('resultsContent');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadFrameworks();
    form.addEventListener('submit', handleFormSubmit);
    loadExampleBtn.addEventListener('click', loadExampleRequirement);
});

/**
 * Load available frameworks from backend
 */
async function loadFrameworks() {
    try {
        const response = await fetch(`${API_BASE}/frameworks`);
        const data = await response.json();

        if (data.success && data.frameworks) {
            frameworkSelect.innerHTML = '';
            data.frameworks.forEach(framework => {
                const option = document.createElement('option');
                option.value = framework;
                option.textContent = framework.charAt(0).toUpperCase() + framework.slice(1);
                frameworkSelect.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Error loading frameworks:', error);
    }
}

/**
 * Load example requirement
 */
async function loadExampleRequirement() {
    try {
        const response = await fetch(`${API_BASE}/examples`);
        const data = await response.json();

        if (data.success && data.examples && data.examples.length > 0) {
            const example = data.examples[Math.floor(Math.random() * data.examples.length)];
            requirementInput.value = example.requirement;
            codeSnippetInput.value = example.code_snippet || '';
            contextInput.value = example.context || '';
        }
    } catch (error) {
        console.error('Error loading example:', error);
        showStatusMessage('Error loading example requirement', 'error');
    }
}

/**
 * Handle form submission
 */
async function handleFormSubmit(e) {
    e.preventDefault();

    const requirement = requirementInput.value.trim();
    if (!requirement) {
        showStatusMessage('Please enter a requirement', 'error');
        return;
    }

    generateBtn.disabled = true;
    showLoadingIndicator();

    try {
        const response = await fetch(`${API_BASE}/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                requirement: requirement,
                code_snippet: codeSnippetInput.value.trim(),
                context: contextInput.value.trim(),
                framework: frameworkSelect.value
            })
        });

        const data = await response.json();

        if (data.success) {
            displayResults(data);
            showStatusMessage(`Generated ${data.count} test case(s) successfully!`, 'success');
        } else {
            showStatusMessage(data.error || 'Error generating test cases', 'error');
        }
    } catch (error) {
        console.error('Error generating test cases:', error);
        showStatusMessage(`Error: ${error.message}`, 'error');
    } finally {
        generateBtn.disabled = false;
        hideLoadingIndicator();
    }
}

/**
 * Display results from backend
 */
function displayResults(data) {
    resultsSection.style.display = 'block';

    // Display test cases
    const testCasesContainer = document.getElementById('testCases');
    if (testCasesContainer && data.test_cases) {
        testCasesContainer.innerHTML = '';
        data.test_cases.forEach((testCase, index) => {
            const card = createTestCaseCard(testCase, index);
            testCasesContainer.appendChild(card);
        });
    }

    // Display generated code
    const codeContainer = document.getElementById('generatedCode');
    if (codeContainer && data.code) {
        codeContainer.innerHTML = '';

        const codeSection = document.createElement('div');
        codeSection.className = 'generated-code';
        codeSection.innerHTML = `
            <h3>Generated ${data.framework.toUpperCase()} Test Code</h3>
            <div class="code-container">
                <code>${escapeHtml(data.code)}</code>
            </div>
        `;
        codeContainer.appendChild(codeSection);

        // Add copy and export buttons
        const btnGroup = document.createElement('div');
        btnGroup.style.display = 'flex';
        btnGroup.style.gap = '10px';
        btnGroup.style.marginBottom = '20px';

        const copyBtn = document.createElement('button');
        copyBtn.className = 'btn-secondary';
        copyBtn.textContent = '📋 Copy Code';
        copyBtn.onclick = () => copyToClipboard(data.code, 'Code copied to clipboard!');

        const exportBtn = document.createElement('button');
        exportBtn.className = 'btn-secondary';
        exportBtn.textContent = '💾 Export';
        exportBtn.onclick = () => exportCode(data.code, data.framework);

        btnGroup.appendChild(copyBtn);
        btnGroup.appendChild(exportBtn);
        codeSection.insertBefore(btnGroup, codeSection.querySelector('.code-container'));
    }

    // Display validation results if available
    if (data.validation) {
        const validationDiv = document.createElement('div');
        validationDiv.className = 'status-message';
        
        if (data.validation.is_valid) {
            validationDiv.className += ' status-success';
            validationDiv.textContent = '✓ Test cases validated successfully';
        } else {
            validationDiv.className += ' status-error';
            validationDiv.textContent = '⚠ Validation warnings: ' + (data.validation.issues || []).join(', ');
        }
        
        resultsContent.insertBefore(validationDiv, resultsContent.firstChild);
    }

    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

/**
 * Create test case card HTML
 */
function createTestCaseCard(testCase, index) {
    const card = document.createElement('div');
    card.className = 'test-case-card';

    let edgeCasesHtml = '';
    if (testCase.edge_cases && testCase.edge_cases.length > 0) {
        edgeCasesHtml = `
            <div class="edge-cases">
                ${testCase.edge_cases.map(ec => `<span class="edge-case-tag">${escapeHtml(ec)}</span>`).join('')}
            </div>
        `;
    }

    const priorityClass = `priority-${(testCase.priority || 'medium').toLowerCase()}`;
    const priorityText = (testCase.priority || 'Medium').charAt(0).toUpperCase() + (testCase.priority || 'Medium').slice(1).toLowerCase();

    card.innerHTML = `
        <div class="test-case-header">
            <div class="test-case-name">Test ${index + 1}: ${escapeHtml(testCase.name)}</div>
            <span class="priority-badge ${priorityClass}">${priorityText}</span>
        </div>
        <div class="test-case-description">${escapeHtml(testCase.description)}</div>
        <div class="test-case-details">
            ${testCase.input ? `
                <div class="detail-item">
                    <span class="detail-label">Input:</span>
                    <span class="detail-value">${escapeHtml(testCase.input)}</span>
                </div>
            ` : ''}
            ${testCase.expected_output ? `
                <div class="detail-item">
                    <span class="detail-label">Expected:</span>
                    <span class="detail-value">${escapeHtml(testCase.expected_output)}</span>
                </div>
            ` : ''}
            ${testCase.test_type ? `
                <div class="detail-item">
                    <span class="detail-label">Type:</span>
                    <span class="detail-value">${escapeHtml(testCase.test_type)}</span>
                </div>
            ` : ''}
        </div>
        ${edgeCasesHtml}
    `;

    return card;
}

/**
 * Show loading indicator
 */
function showLoadingIndicator() {
    resultsSection.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p>Generating test cases with AI... This may take a moment.</p>
        </div>
    `;
    resultsSection.style.display = 'block';
}

/**
 * Hide loading indicator
 */
function hideLoadingIndicator() {
    // Results will be displayed by displayResults()
}

/**
 * Show status message
 */
function showStatusMessage(message, type = 'success') {
    const messageDiv = document.createElement('div');
    messageDiv.className = `status-message status-${type}`;
    
    const icon = type === 'success' ? '✓' : '✕';
    messageDiv.textContent = `${icon} ${message}`;
    
    const target = resultsSection.style.display === 'none' ? inputSection : resultsSection;
    target.insertBefore(messageDiv, target.firstChild);
    
    // Auto-remove after 5 seconds
    setTimeout(() => messageDiv.remove(), 5000);
}

/**
 * Copy text to clipboard
 */
function copyToClipboard(text, successMessage) {
    navigator.clipboard.writeText(text).then(() => {
        showCopyFeedback(successMessage);
    }).catch(err => {
        console.error('Failed to copy:', err);
        showStatusMessage('Failed to copy to clipboard', 'error');
    });
}

/**
 * Show copy feedback
 */
function showCopyFeedback(message) {
    const feedback = document.createElement('div');
    feedback.className = 'copy-success';
    feedback.textContent = `✓ ${message}`;
    document.body.appendChild(feedback);
    
    setTimeout(() => feedback.remove(), 3000);
}

/**
 * Export code to file
 */
function exportCode(code, framework) {
    const element = document.createElement('a');
    const file = new Blob([code], { type: 'text/plain' });
    element.href = URL.createObjectURL(file);
    
    const timestamp = new Date().toISOString().split('T')[0];
    element.download = `test_cases_${framework}_${timestamp}.py`;
    
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
    
    showCopyFeedback('Code exported successfully!');
}

/**
 * Escape HTML special characters
 */
function escapeHtml(text) {
    if (!text) return '';
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}
