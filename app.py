from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import subprocess
import json
import re
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)

# Rate limiting to prevent abuse
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["100 per day", "10 per hour"],
    storage_uri="memory://"
)

# Configuration
MAX_SCAN_TIME = 300  # 5 minutes timeout
ALLOWED_REGISTRIES = ['docker.io', 'ghcr.io', 'quay.io', 'gcr.io']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.route('/api/scan', methods=['POST'])
@limiter.limit("10 per hour")  # Max 10 scans per hour per IP
def scan_image():
    """Scan a Docker image for vulnerabilities"""
    try:
        data = request.get_json()
        image_name = data.get('image', '').strip()
        
        if not image_name:
            return jsonify({'error': 'Image name is required'}), 400
        
        # Validate image format
        if not validate_image_format(image_name):
            return jsonify({
                'error': 'Invalid image format',
                'message': 'Please use format: image:tag (e.g., nginx:latest)'
            }), 400
        
        # Normalize image name
        normalized_image = normalize_image_name(image_name)
        
        # Pull the image
        app.logger.info(f'Pulling image: {normalized_image}')
        pull_result = pull_image(normalized_image)
        if not pull_result['success']:
            return jsonify({
                'error': 'Failed to pull image',
                'message': pull_result['error']
            }), 400
        
        # Scan with Trivy
        app.logger.info(f'Scanning image: {normalized_image}')
        scan_result = scan_with_trivy(normalized_image)
        if not scan_result['success']:
            return jsonify({
                'error': 'Scan failed',
                'message': scan_result['error']
            }), 500
        
        # Parse and return results
        vulnerabilities = parse_trivy_results(scan_result['data'])
        
        # Clean up - remove the pulled image
        cleanup_image(normalized_image)
        
        return jsonify({
            'image': normalized_image,
            'scan_time': datetime.now().isoformat(),
            'summary': vulnerabilities['summary'],
            'vulnerabilities': vulnerabilities['items']
        })
        
    except Exception as e:
        app.logger.error(f'Scan error: {str(e)}')
        return jsonify({'error': 'Internal server error', 'message': str(e)}), 500

def validate_image_format(image_name):
    """Validate Docker image name format"""
    # Basic validation: alphanumeric, dots, slashes, colons, hyphens, underscores
    pattern = r'^[a-zA-Z0-9][a-zA-Z0-9._/-]*[a-zA-Z0-9](:[a-zA-Z0-9._-]+)?$'
    return bool(re.match(pattern, image_name))

def normalize_image_name(image_name):
    """Normalize image name to include registry if not specified"""
    # If no registry specified, assume docker.io
    if '/' not in image_name or image_name.count('/') == 0:
        return f'docker.io/library/{image_name}'
    elif not any(image_name.startswith(registry) for registry in ['docker.io', 'ghcr.io', 'quay.io', 'gcr.io']):
        # If it has a slash but no recognized registry, assume docker.io
        return f'docker.io/{image_name}'
    return image_name

def pull_image(image_name):
    """Pull Docker image"""
    try:
        result = subprocess.run(
            ['docker', 'pull', image_name],
            capture_output=True,
            text=True,
            timeout=MAX_SCAN_TIME
        )
        
        if result.returncode != 0:
            error_msg = result.stderr.lower()
            if 'not found' in error_msg or 'does not exist' in error_msg:
                return {
                    'success': False,
                    'error': f'Image "{image_name}" not found. Please check the image name and tag.'
                }
            elif 'unauthorized' in error_msg or 'forbidden' in error_msg:
                return {
                    'success': False,
                    'error': 'Image is private or requires authentication. Only public images are supported.'
                }
            else:
                return {
                    'success': False,
                    'error': f'Failed to pull image: {result.stderr}'
                }
        
        return {'success': True}
        
    except subprocess.TimeoutExpired:
        return {'success': False, 'error': 'Image pull timed out. The image may be too large.'}
    except FileNotFoundError:
        return {'success': False, 'error': 'Docker is not installed or not in PATH'}
    except Exception as e:
        return {'success': False, 'error': f'Unexpected error: {str(e)}'}

def scan_with_trivy(image_name):
    """Scan image with Trivy"""
    try:
        result = subprocess.run(
            [
                'trivy', 'image',
                '--format', 'json',
                '--quiet',
                image_name
            ],
            capture_output=True,
            text=True,
            timeout=MAX_SCAN_TIME
        )
        
        if result.returncode != 0 and not result.stdout:
            return {
                'success': False,
                'error': f'Trivy scan failed: {result.stderr}'
            }
        
        # Trivy returns JSON even on non-zero exit codes if vulnerabilities found
        try:
            scan_data = json.loads(result.stdout)
            return {'success': True, 'data': scan_data}
        except json.JSONDecodeError:
            return {
                'success': False,
                'error': 'Failed to parse Trivy output'
            }
        
    except subprocess.TimeoutExpired:
        return {'success': False, 'error': 'Scan timed out'}
    except FileNotFoundError:
        return {'success': False, 'error': 'Trivy is not installed or not in PATH'}
    except Exception as e:
        return {'success': False, 'error': f'Unexpected error: {str(e)}'}

def parse_trivy_results(trivy_data):
    """Parse Trivy JSON output"""
    vulnerabilities = []
    summary = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
    
    # Extract vulnerabilities from all results
    for result in trivy_data.get('Results', []):
        for vuln in result.get('Vulnerabilities', []):
            severity = vuln.get('Severity', 'UNKNOWN').upper()
            
            # Count by severity
            if severity in summary:
                summary[severity.lower()] += 1
            
            vulnerabilities.append({
                'vulnerability_id': vuln.get('VulnerabilityID', 'N/A'),
                'package_name': vuln.get('PkgName', 'N/A'),
                'installed_version': vuln.get('InstalledVersion', 'N/A'),
                'fixed_version': vuln.get('FixedVersion', ''),
                'severity': severity,
                'title': vuln.get('Title', ''),
                'description': vuln.get('Description', '')
            })
    
    return {
        'summary': summary,
        'items': vulnerabilities
    }

def cleanup_image(image_name):
    """Remove pulled image to save space"""
    try:
        subprocess.run(
            ['docker', 'rmi', image_name],
            capture_output=True,
            timeout=30
        )
    except Exception as e:
        app.logger.warning(f'Failed to cleanup image {image_name}: {str(e)}')

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
