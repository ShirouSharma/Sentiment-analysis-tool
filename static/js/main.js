// Sentiment Analysis Tool - Frontend JavaScript

// Tab Switching
document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', () => {
        // Remove active class from all tabs and contents
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

        // Add active class to clicked tab
        tab.classList.add('active');

        // Show corresponding content
        const tabName = tab.getAttribute('data-tab');
        document.getElementById(`${tabName}-tab`).classList.add('active');

        // Clear results when switching tabs
        clearResults();
    });
});

// Single Text Analysis
document.getElementById('single-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const text = document.getElementById('text-input').value.trim();

    if (!text) {
        showAlert('Please enter some text to analyze', 'error');
        return;
    }

    showLoading(true);
    clearResults();

    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Analysis failed');
        }

        displaySingleResult(data);
    } catch (error) {
        showAlert(error.message, 'error');
    } finally {
        showLoading(false);
    }
});

// File Upload Handling
const fileUpload = document.getElementById('file-upload');
const fileInput = document.getElementById('file-input');
const fileName = document.getElementById('file-name');
const batchAnalyzeBtn = document.getElementById('batch-analyze-btn');

fileUpload.addEventListener('click', () => {
    fileInput.click();
});

fileUpload.addEventListener('dragover', (e) => {
    e.preventDefault();
    fileUpload.classList.add('dragover');
});

fileUpload.addEventListener('dragleave', () => {
    fileUpload.classList.remove('dragover');
});

fileUpload.addEventListener('drop', (e) => {
    e.preventDefault();
    fileUpload.classList.remove('dragover');

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        fileInput.files = files;
        handleFileSelect();
    }
});

fileInput.addEventListener('change', handleFileSelect);

function handleFileSelect() {
    const file = fileInput.files[0];

    if (file) {
        const fileSize = (file.size / 1024 / 1024).toFixed(2); // MB
        fileName.innerHTML = `<strong>Selected:</strong> ${file.name} (${fileSize} MB)`;
        batchAnalyzeBtn.disabled = false;
    } else {
        fileName.innerHTML = '';
        batchAnalyzeBtn.disabled = true;
    }
}

// Batch Analysis
batchAnalyzeBtn.addEventListener('click', async () => {
    const file = fileInput.files[0];

    if (!file) {
        showAlert('Please select a file first', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    showLoading(true);
    clearResults();

    try {
        const response = await fetch('/analyze_batch', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Batch analysis failed');
        }

        displayBatchResults(data);
    } catch (error) {
        showAlert(error.message, 'error');
    } finally {
        showLoading(false);
    }
});

// Display Single Result
function displaySingleResult(data) {
    const resultDiv = document.getElementById('single-result');

    const sentimentClass = `sentiment-${data.sentiment}`;
    const confidencePercent = (data.confidence * 100).toFixed(1);

    resultDiv.innerHTML = `
        <div class="result-card">
            <h3>Analysis Result</h3>
            <div class="mt-3">
                <p><strong>Sentiment:</strong> <span class="sentiment-badge ${sentimentClass}">${data.sentiment}</span></p>
                <p class="mt-2"><strong>Confidence:</strong> ${confidencePercent}%</p>
                <div class="confidence-bar">
                    <div class="confidence-fill" style="width: ${confidencePercent}%"></div>
                </div>
            </div>
            
            <div class="mt-3">
                <h4>Probability Distribution:</h4>
                <p>😊 Positive: ${(data.probabilities.positive * 100).toFixed(1)}%</p>
                <p>😐 Neutral: ${(data.probabilities.neutral * 100).toFixed(1)}%</p>
                <p>😞 Negative: ${(data.probabilities.negative * 100).toFixed(1)}%</p>
            </div>
        </div>
    `;

    resultDiv.classList.remove('hidden');
}

// Display Batch Results
function displayBatchResults(data) {
    const resultDiv = document.getElementById('batch-result');

    // Count sentiments
    const sentimentCounts = {
        positive: 0,
        neutral: 0,
        negative: 0
    };

    data.results.forEach(result => {
        if (sentimentCounts.hasOwnProperty(result.sentiment)) {
            sentimentCounts[result.sentiment]++;
        }
    });

    // Calculate average confidence
    const avgConfidence = data.results.reduce((sum, r) => sum + r.confidence, 0) / data.results.length;

    let html = `
        <div class="result-card">
            <h3>Batch Analysis Results</h3>
            <p class="mt-2"><strong>Total Texts Analyzed:</strong> ${data.total_analyzed}</p>
            <p><strong>Average Confidence:</strong> ${(avgConfidence * 100).toFixed(1)}%</p>
            
            <div class="mt-3">
                <h4>Sentiment Distribution:</h4>
                <p>😊 Positive: ${sentimentCounts.positive} (${((sentimentCounts.positive / data.total_analyzed) * 100).toFixed(1)}%)</p>
                <p>😐 Neutral: ${sentimentCounts.neutral} (${((sentimentCounts.neutral / data.total_analyzed) * 100).toFixed(1)}%)</p>
                <p>😞 Negative: ${sentimentCounts.negative} (${((sentimentCounts.negative / data.total_analyzed) * 100).toFixed(1)}%)</p>
            </div>
            
            <div class="mt-3">
                <a href="/download_results" class="btn btn-secondary">
                    <span>💾 Download Results CSV</span>
                </a>
            </div>
        </div>
    `;

    // Add visualizations
    if (data.visualizations && Object.keys(data.visualizations).length > 0) {
        html += `
            <div class="visualizations">
                <h3 class="mt-4">Visualizations</h3>
                <div class="viz-grid">
        `;

        const vizTitles = {
            'pie_chart': 'Sentiment Distribution (Pie Chart)',
            'bar_chart': 'Sentiment Distribution (Bar Chart)',
            'confidence_distribution': 'Confidence Score Distribution',
            'word_cloud_all': 'Word Cloud - All Sentiments',
            'word_cloud_positive': 'Word Cloud - Positive',
            'word_cloud_negative': 'Word Cloud - Negative',
            'timeline': 'Sentiment Timeline'
        };

        for (const [key, base64] of Object.entries(data.visualizations)) {
            html += `
                <div class="viz-card">
                    <h4>${vizTitles[key] || key}</h4>
                    <img src="data:image/png;base64,${base64}" alt="${vizTitles[key] || key}">
                </div>
            `;
        }

        html += `
                </div>
            </div>
        `;
    }

    resultDiv.innerHTML = html;
    resultDiv.classList.remove('hidden');
}

// Utility Functions
function showLoading(show) {
    const loadingDiv = document.getElementById('loading');
    if (show) {
        loadingDiv.classList.remove('hidden');
    } else {
        loadingDiv.classList.add('hidden');
    }
}

function clearResults() {
    document.getElementById('single-result').classList.add('hidden');
    document.getElementById('batch-result').classList.add('hidden');

    // Remove any existing alerts
    document.querySelectorAll('.alert').forEach(alert => alert.remove());
}

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;

    const container = document.querySelector('.container');
    container.insertBefore(alertDiv, container.firstChild);

    // Auto-remove after 5 seconds
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// Sample text suggestions
const sampleTexts = [
    "This product is absolutely amazing! Best purchase I've made all year!",
    "Terrible service. Very disappointed and frustrated.",
    "It's okay. Nothing special but does the job.",
    "I love this so much! Highly recommend to everyone!",
    "Worst experience ever. Complete waste of money."
];

// Add sample text button (optional enhancement)
document.addEventListener('DOMContentLoaded', () => {
    const textInput = document.getElementById('text-input');

    // Add placeholder with random sample on focus
    textInput.addEventListener('focus', () => {
        if (!textInput.value) {
            const randomSample = sampleTexts[Math.floor(Math.random() * sampleTexts.length)];
            textInput.placeholder = `Try: "${randomSample}"`;
        }
    });
});
