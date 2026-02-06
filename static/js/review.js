// Global variables
let totalReviews = 0;
let totalIssues = 0;
let totalLines = 0;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadStatistics();
    setupEventListeners();
    updateCodeStats();
});

function setupEventListeners() {
    const codeInput = document.getElementById('codeInput');
    if (codeInput) {
        codeInput.addEventListener('input', updateCodeStats);
    }
}

// Update code statistics
function updateCodeStats() {
    const codeInput = document.getElementById('codeInput');
    const lineCount = document.getElementById('lineCount');
    const charCount = document.getElementById('charCount');
    
    if (!codeInput) return;
    
    const code = codeInput.value;
    const lines = code.split('\n').length;
    const chars = code.length;
    
    if (lineCount) lineCount.textContent = `Lines: ${lines}`;
    if (charCount) charCount.textContent = `Characters: ${chars}`;
}

// Main review function - NOW CALLS BACKEND!
async function reviewCode() {
    const code = document.getElementById('codeInput').value.trim();
    const language = document.getElementById('language').value;
    const resultsContainer = document.getElementById('resultsContainer');
    const reviewBtn = document.getElementById('reviewBtn');

    if (!code) {
        alert('Please enter some code to review!');
        return;
    }

    // Disable button
    if (reviewBtn) {
        reviewBtn.disabled = true;
        reviewBtn.innerHTML = '<div class="spinner"></div> Analyzing...';
    }

    showLoading(resultsContainer);

    try {
        // FIXED: Now calling BACKEND instead of Claude API directly!
        const response = await fetch('/api/review', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                code: code,
                language: language
            })
        });

        const data = await response.json();
        
        if (!data.success) {
            throw new Error(data.error || 'Review failed');
        }

        // Display results
        displayResults(data.data, language);
        
        // Update statistics
        await updateStatsDisplay();

    } catch (error) {
        console.error('Review error:', error);
        showError(resultsContainer, error.message);
    } finally {
        // Re-enable button
        if (reviewBtn) {
            reviewBtn.disabled = false;
            reviewBtn.innerHTML = `
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M9 11l3 3L22 4"></path>
                    <path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"></path>
                </svg>
                Review Code
            `;
        }
    }
}

// Show loading state
function showLoading(container) {
    container.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p style="color: var(--text-secondary);">AI is analyzing your code...</p>
        </div>
    `;
}

// Show error
function showError(container, message) {
    container.innerHTML = `
        <div class="review-section">
            <div class="status-badge error">⚠ Error</div>
            <p style="margin-top: 1rem; color: var(--text-secondary);">${escapeHtml(message)}</p>
        </div>
    `;
}

// Display results
function displayResults(review, language) {
    const resultsContainer = document.getElementById('resultsContainer');
    
    let issuesHTML = '';
    if (review.hasIssues && review.issues && review.issues.length > 0) {
        const criticalIssues = review.issues.filter(i => i.severity === 'Critical').length;
        const highIssues = review.issues.filter(i => i.severity === 'High').length;
        
        issuesHTML = `
            <div class="review-section">
                <div class="review-header" style="display: flex; gap: 1rem; align-items: center; margin-bottom: 1rem;">
                    <span class="status-badge error">⚠ ${review.issues.length} Issue(s) Found</span>
                    ${criticalIssues > 0 ? `<span class="status-badge error">${criticalIssues} Critical</span>` : ''}
                    ${highIssues > 0 ? `<span class="status-badge" style="background: rgba(241, 196, 15, 0.1); color: var(--accent-warning); border: 1px solid var(--accent-warning);">${highIssues} High</span>` : ''}
                </div>
                <ul class="issue-list" style="margin-top: 1rem; list-style: none; padding: 0;">
                    ${review.issues.map(issue => `
                        <li class="issue-item">
                            <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                                <div class="issue-type">${issue.type}</div>
                                ${issue.severity ? `<span style="background: rgba(255, 71, 87, 0.2); color: var(--accent-error); padding: 0.25rem 0.5rem; border-radius: 4px; font-size: 0.75rem; font-weight: 700;">${issue.severity}</span>` : ''}
                            </div>
                            <div class="issue-description">${escapeHtml(issue.description)}</div>
                            ${issue.suggestion ? `<div style="margin-top: 0.75rem; padding: 0.75rem; background: var(--bg-secondary); border-left: 3px solid var(--accent-success); border-radius: 4px;"><strong style="color: var(--accent-success);">💡 Suggestion:</strong> ${escapeHtml(issue.suggestion)}</div>` : ''}
                        </li>
                    `).join('')}
                </ul>
            </div>
        `;
    } else {
        issuesHTML = `
            <div class="review-section">
                <div class="status-badge success">✓ No Issues Found</div>
                <p style="margin-top: 1rem; color: var(--text-secondary);">Your code looks good! No critical issues detected.</p>
            </div>
        `;
    }

    let improvementsHTML = '';
    if (review.improvements && review.improvements.length > 0) {
        improvementsHTML = `
            <div class="review-section">
                <h3 style="margin-bottom: 1rem; font-size: 1.1rem; color: var(--accent-success);">✨ Improvements Made</h3>
                <ul style="list-style: none; padding: 0;">
                    ${review.improvements.map(imp => `
                        <li style="padding: 0.5rem 0; color: var(--text-secondary); border-bottom: 1px solid var(--border);">
                            ✓ ${escapeHtml(imp)}
                        </li>
                    `).join('')}
                </ul>
            </div>
        `;
    }

    let bestPracticesHTML = '';
    if (review.bestPractices && review.bestPractices.length > 0) {
        bestPracticesHTML = `
            <div class="review-section">
                <h3 style="margin-bottom: 1rem; font-size: 1.1rem; color: var(--accent-primary);">📚 Best Practices</h3>
                <ul style="list-style: none; padding: 0;">
                    ${review.bestPractices.map(bp => `
                        <li style="padding: 0.5rem 0; color: var(--text-secondary); border-bottom: 1px solid var(--border);">
                            💡 ${escapeHtml(bp)}
                        </li>
                    `).join('')}
                </ul>
            </div>
        `;
    }

    resultsContainer.innerHTML = `
        <div class="review-section">
            <h3 style="margin-bottom: 0.75rem; font-size: 1.1rem; color: var(--accent-primary);">📋 Summary</h3>
            <p style="color: var(--text-secondary); line-height: 1.6;">${escapeHtml(review.summary)}</p>
        </div>

        ${issuesHTML}
        ${improvementsHTML}
        ${bestPracticesHTML}

        ${review.correctedCode ? `
            <div class="review-section">
                <div class="code-block">
                    <div class="code-header">
                        <span style="font-weight: 700; color: var(--text-secondary); display: flex; align-items: center; gap: 0.5rem;">
                            <span>✨</span> Corrected Code
                        </span>
                        <button class="copy-btn" onclick="copyCode()">Copy Code</button>
                    </div>
                    <pre style="margin: 0; overflow-x: auto;"><code id="correctedCode" style="font-family: 'JetBrains Mono', monospace; font-size: 0.9rem; line-height: 1.6;">${escapeHtml(review.correctedCode)}</code></pre>
                </div>
            </div>
        ` : ''}
    `;
}

// Copy code to clipboard
function copyCode() {
    const code = document.getElementById('correctedCode').textContent;
    navigator.clipboard.writeText(code).then(() => {
        const btn = event.target;
        const originalText = btn.textContent;
        btn.textContent = '✓ Copied!';
        btn.style.background = 'var(--accent-success)';
        btn.style.color = 'white';
        btn.style.borderColor = 'var(--accent-success)';
        
        setTimeout(() => {
            btn.textContent = originalText;
            btn.style.background = '';
            btn.style.color = '';
            btn.style.borderColor = '';
        }, 2000);
    });
}

// Clear all
function clearAll() {
    document.getElementById('codeInput').value = '';
    document.getElementById('resultsContainer').innerHTML = `
        <div class="empty-state">
            <svg class="empty-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <circle cx="12" cy="12" r="10"></circle>
                <path d="M12 16v-4"></path>
                <path d="M12 8h.01"></path>
            </svg>
            <h3>Ready to Review</h3>
            <p>Paste your code and click "Review Code" to get AI-powered analysis</p>
        </div>
    `;
    updateCodeStats();
}

// Load example code
function loadExample() {
    const language = document.getElementById('language').value;
    const examples = {
        javascript: `function calculateTotal(items) {
    let total = 0;
    for (i = 0; i < items.length; i++) {
        total = total + items[i].price;
    }
    return total;
}`,
        python: `def divide_numbers(a, b):
    result = a / b
    return result`,
        java: `public class Calculator {
    public int divide(int a, int b) {
        return a / b;
    }
}`
    };
    
    const example = examples[language] || examples.javascript;
    document.getElementById('codeInput').value = example;
    updateCodeStats();
}

// Load statistics from server
async function loadStatistics() {
    try {
        const response = await fetch('/api/statistics');
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('totalReviews').textContent = data.data.totalReviews || 0;
            document.getElementById('issuesFound').textContent = data.data.totalIssues || 0;
            document.getElementById('linesAnalyzed').textContent = data.data.totalLines || 0;
        }
    } catch (error) {
        console.error('Failed to load statistics:', error);
    }
}

// Update stats display
async function updateStatsDisplay() {
    await loadStatistics();
}

// Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}