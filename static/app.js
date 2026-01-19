const API_URL = '/api/scan';

const form = document.getElementById('scanForm');
const imageInput = document.getElementById('imageInput');
const scanButton = document.getElementById('scanButton');
const resultsDiv = document.getElementById('results');
const errorDiv = document.getElementById('error');
const loadingDiv = document.getElementById('loading');
const exampleButtons = document.querySelectorAll('.example-btn');

let currentScanData = null;

// Example button click handlers
exampleButtons.forEach(btn => {
    btn.addEventListener('click', () => {
        imageInput.value = btn.dataset.image;
        imageInput.focus();
    });
});

// Form submission
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const imageName = imageInput.value.trim();
    
    if (!imageName) {
        showError('Please enter an image name', 'Image name cannot be empty');
        return;
    }
    
    await scanImage(imageName);
});

// Download JSON button
document.getElementById('downloadBtn').addEventListener('click', () => {
    if (!currentScanData) return;
    
    const dataStr = JSON.stringify(currentScanData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `scan-${currentScanData.image.replace(/[:/]/g, '-')}-${Date.now()}.json`;
    link.click();
    URL.revokeObjectURL(url);
});

async function scanImage(imageName) {
    // Hide previous results/errors
    resultsDiv.style.display = 'none';
    errorDiv.style.display = 'none';
    
    // Show loading
    loadingDiv.style.display = 'block';
    document.getElementById('loadingMessage').textContent = 'Pulling and scanning image...';
    
    // Disable form
    scanButton.disabled = true;
    imageInput.disabled = true;
    
    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ image: imageName })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Scan failed');
        }
        
        // Store scan data
        currentScanData = data;
        
        // Display results
        displayResults(data);
        
    } catch (error) {
        console.error('Scan error:', error);
        showError(
            error.message || 'Scan Failed',
            'Unable to scan the image. Please check the image name and try again.',
            getSuggestions(error.message)
        );
    } finally {
        // Hide loading and re-enable form
        loadingDiv.style.display = 'none';
        scanButton.disabled = false;
        imageInput.disabled = false;
    }
}

function displayResults(data) {
    // Hide error and loading
    errorDiv.style.display = 'none';
    loadingDiv.style.display = 'none';
    
    // Show results
    resultsDiv.style.display = 'block';
    
    // Set image info
    document.getElementById('imageName').textContent = data.image;
    document.getElementById('scanTime').textContent = `Scanned at ${new Date(data.scan_time).toLocaleString()}`;
    
    // Set summary counts
    document.getElementById('criticalCount').textContent = data.summary.critical;
    document.getElementById('highCount').textContent = data.summary.high;
    document.getElementById('mediumCount').textContent = data.summary.medium;
    document.getElementById('lowCount').textContent = data.summary.low;
    
    // Display vulnerabilities
    const vulnList = document.getElementById('vulnerabilitiesList');
    vulnList.innerHTML = '';
    
    if (data.vulnerabilities.length === 0) {
        vulnList.innerHTML = '<p style="text-align: center; color: #4caf50; font-size: 1.2rem; padding: 40px;">✅ No vulnerabilities found! This image is clean.</p>';
    } else {
        // Sort by severity
        const severityOrder = { 'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3 };
        data.vulnerabilities.sort((a, b) => severityOrder[a.severity] - severityOrder[b.severity]);
        
        data.vulnerabilities.forEach(vuln => {
            const vulnItem = createVulnerabilityItem(vuln);
            vulnList.appendChild(vulnItem);
        });
    }
    
    // Scroll to results
    resultsDiv.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function createVulnerabilityItem(vuln) {
    const div = document.createElement('div');
    div.className = `vulnerability-item ${vuln.severity.toLowerCase()}`;
    
    div.innerHTML = `
        <div class="vuln-header">
            <div class="vuln-id">${vuln.vulnerability_id}</div>
            <span class="severity-badge ${vuln.severity.toLowerCase()}">${vuln.severity}</span>
        </div>
        <div class="vuln-details">
            <p><span class="vuln-package">Package:</span> ${vuln.package_name} ${vuln.installed_version}</p>
            ${vuln.fixed_version ? `<p><strong>Fixed in:</strong> ${vuln.fixed_version}</p>` : '<p><strong>Fix:</strong> No fix available yet</p>'}
            ${vuln.title ? `<p><strong>Title:</strong> ${vuln.title}</p>` : ''}
        </div>
    `;
    
    return div;
}

function showError(title, message, suggestions = []) {
    // Hide results and loading
    resultsDiv.style.display = 'none';
    loadingDiv.style.display = 'none';
    
    // Show error
    errorDiv.style.display = 'block';
    
    document.getElementById('errorTitle').textContent = title;
    document.getElementById('errorMessage').textContent = message;
    
    const suggestionsDiv = document.getElementById('errorSuggestions');
    if (suggestions.length > 0) {
        suggestionsDiv.style.display = 'block';
        suggestionsDiv.innerHTML = '<strong>Suggestions:</strong><ul>' + 
            suggestions.map(s => `<li>${s}</li>`).join('') + 
            '</ul>';
    } else {
        suggestionsDiv.style.display = 'none';
    }
    
    // Scroll to error
    errorDiv.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function getSuggestions(errorMessage) {
    const suggestions = [];
    
    if (errorMessage.includes('not found') || errorMessage.includes('does not exist')) {
        suggestions.push('Check the spelling of the image name');
        suggestions.push('Verify the tag exists (try without tag for :latest)');
        suggestions.push('Ensure the image is public (private images not supported)');
    } else if (errorMessage.includes('pull') || errorMessage.includes('download')) {
        suggestions.push('Check your internet connection');
        suggestions.push('The registry may be temporarily unavailable');
        suggestions.push('Try again in a few moments');
    } else if (errorMessage.includes('invalid') || errorMessage.includes('format')) {
        suggestions.push('Use format: image:tag (e.g., nginx:latest)');
        suggestions.push('Or: registry/image:tag (e.g., docker.io/library/nginx:latest)');
    } else {
        suggestions.push('Try a different image');
        suggestions.push('Check if the image name is correct');
        suggestions.push('Contact support if the problem persists');
    }
    
    return suggestions;
}
