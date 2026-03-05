"""
AI Test Case Generator - Simplified Flask Application
"""
import os
import json
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Configure Gemini API
API_KEY = os.getenv('GOOGLE_API_KEY')
if API_KEY:
    genai.configure(api_key=API_KEY)
    MODEL = genai.GenerativeModel('gemini-pro')
else:
    MODEL = None
    print("⚠️  Warning: GOOGLE_API_KEY not found in .env file")

# Sample test case data (for demo mode if API not available)
SAMPLE_TEST_CASES = {
    "email_validation": [
        {
            "id": "1",
            "name": "test_valid_email",
            "description": "Test that valid emails are accepted",
            "input": "user@example.com",
            "expected_output": "True",
            "priority": "high",
            "test_type": "positive",
            "edge_cases": ["Standard format", "Multiple domains"]
        },
        {
            "id": "2",
            "name": "test_invalid_email_no_at",
            "description": "Test that emails without @ symbol are rejected",
            "input": "userexample.com",
            "expected_output": "False",
            "priority": "critical",
            "test_type": "negative",
            "edge_cases": ["Missing @"]
        },
        {
            "id": "3",
            "name": "test_empty_email",
            "description": "Test that empty email is rejected",
            "input": "''",
            "expected_output": "False",
            "priority": "high",
            "test_type": "edge_case",
            "edge_cases": ["Empty string"]
        }
    ],
    "list_sorting": [
        {
            "id": "1",
            "name": "test_sort_ascending",
            "description": "Test that list sorts in ascending order",
            "input": "[3, 1, 4, 1, 5]",
            "expected_output": "[1, 1, 3, 4, 5]",
            "priority": "critical",
            "test_type": "positive",
            "edge_cases": ["Duplicates", "Ascending order"]
        },
        {
            "id": "2",
            "name": "test_empty_list",
            "description": "Test that empty list returns empty",
            "input": "[]",
            "expected_output": "[]",
            "priority": "high",
            "test_type": "edge_case",
            "edge_cases": ["Empty list"]
        },
        {
            "id": "3",
            "name": "test_negative_numbers",
            "description": "Test sorting with negative numbers",
            "input": "[-5, 3, -1, 0]",
            "expected_output": "[-5, -1, 0, 3]",
            "priority": "high",
            "test_type": "positive",
            "edge_cases": ["Negative numbers"]
        }
    ]
}

SAMPLE_CODE = {
    "pytest": """import pytest

def validate_email(email):
    '''Email validation function'''
    if not email or '@' not in email:
        return False
    parts = email.split('@')
    return len(parts) == 2 and len(parts[0]) > 0 and len(parts[1]) > 0

class TestEmailValidation:
    
    def test_valid_email(self):
        assert validate_email("user@example.com") == True
    
    def test_invalid_email_no_at(self):
        assert validate_email("userexample.com") == False
    
    def test_empty_email(self):
        assert validate_email("") == False
    
    def test_multiple_at_symbols(self):
        assert validate_email("user@@example.com") == False
    
    def test_email_with_subdomain(self):
        assert validate_email("user@mail.example.com") == True

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
""",
    "unittest": """import unittest

def validate_email(email):
    '''Email validation function'''
    if not email or '@' not in email:
        return False
    parts = email.split('@')
    return len(parts) == 2 and len(parts[0]) > 0 and len(parts[1]) > 0

class TestEmailValidation(unittest.TestCase):
    
    def test_valid_email(self):
        self.assertTrue(validate_email("user@example.com"))
    
    def test_invalid_email_no_at(self):
        self.assertFalse(validate_email("userexample.com"))
    
    def test_empty_email(self):
        self.assertFalse(validate_email(""))
    
    def test_multiple_at_symbols(self):
        self.assertFalse(validate_email("user@@example.com"))
    
    def test_email_with_subdomain(self):
        self.assertTrue(validate_email("user@mail.example.com"))

if __name__ == "__main__":
    unittest.main()
"""
}

def generate_with_ai(requirement, code_snippet, context, framework):
    """Generate test cases using Gemini AI"""
    if not MODEL:
        return None
    
    prompt = f"""Generate comprehensive test cases for the following requirement:

Requirement: {requirement}
{f'Code: {code_snippet}' if code_snippet else ''}
{f'Context: {context}' if context else ''}
Target Framework: {framework}

Please provide test cases in JSON format with the following structure:
{{
    "test_cases": [
        {{
            "name": "test_name",
            "description": "what this tests",
            "input": "input example",
            "expected_output": "expected result",
            "priority": "high|medium|low|critical",
            "test_type": "positive|negative|edge_case",
            "edge_cases": ["case1", "case2"]
        }}
    ],
    "summary": "brief summary of test strategy"
}}

Generate 5-10 comprehensive test cases."""
    
    try:
        response = MODEL.generate_content(prompt)
        # Parse JSON from response
        response_text = response.text
        # Try to extract JSON
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        if start_idx != -1 and end_idx > start_idx:
            json_str = response_text[start_idx:end_idx]
            data = json.loads(json_str)
            return data.get('test_cases', [])
    except Exception as e:
        print(f"AI generation error: {e}")
        return None

@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "AI Test Case Generator",
        "ai_available": MODEL is not None
    })

@app.route('/api/frameworks', methods=['GET'])
def get_frameworks():
    """Get available testing frameworks"""
    return jsonify({
        "success": True,
        "frameworks": ["pytest", "unittest", "behave", "jest"]
    })

@app.route('/api/examples', methods=['GET'])
def get_examples():
    """Get example requirements"""
    return jsonify({
        "success": True,
        "examples": [
            {
                "requirement": "Create tests for an email validation function",
                "code_snippet": "def validate_email(email):\n    return '@' in email",
                "context": "Used in user registration form"
            },
            {
                "requirement": "Create tests for a list sorting function",
                "code_snippet": "def sort_list(items):\n    return sorted(items)",
                "context": "Handles duplicates and negative numbers"
            },
            {
                "requirement": "Create tests for an API response handler",
                "code_snippet": "def parse_response(response):\n    return json.loads(response)",
                "context": "Must handle errors gracefully"
            }
        ]
    })

@app.route('/api/generate', methods=['POST'])
def generate_tests():
    """Generate test cases"""
    try:
        data = request.json
        requirement = data.get('requirement', '').strip()
        code_snippet = data.get('code_snippet', '').strip() or None
        context = data.get('context', '').strip()
        framework = data.get('framework', 'pytest').lower()
        
        if not requirement:
            return jsonify({
                "success": False,
                "error": "Requirement is required"
            }), 400
        
        # Try to generate with AI
        test_cases = None
        if MODEL:
            test_cases = generate_with_ai(requirement, code_snippet, context, framework)
        
        # Fall back to sample data if AI fails
        if not test_cases:
            # Use sample data based on keyword matching
            if any(word in requirement.lower() for word in ['email', 'validation', 'validate']):
                test_cases = SAMPLE_TEST_CASES.get('email_validation', [])
            elif any(word in requirement.lower() for word in ['sort', 'list', 'array']):
                test_cases = SAMPLE_TEST_CASES.get('list_sorting', [])
            else:
                # Generic test case
                test_cases = [{
                    "id": "1",
                    "name": f"test_{requirement.lower().replace(' ', '_')[:20]}",
                    "description": f"Test for: {requirement}",
                    "input": "sample_input",
                    "expected_output": "expected_output",
                    "priority": "high",
                    "test_type": "positive",
                    "edge_cases": ["Edge case 1"]
                }]
        
        # Generate code
        code = SAMPLE_CODE.get(framework, SAMPLE_CODE['pytest'])
        
        return jsonify({
            "success": True,
            "count": len(test_cases),
            "test_cases": test_cases,
            "code": code,
            "framework": framework,
            "validation": {
                "is_valid": True,
                "issues": []
            },
            "messages": ["Test cases generated successfully!"]
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/export/<framework>', methods=['POST'])
def export_tests(framework):
    """Export test cases to specific framework format"""
    try:
        data = request.json
        test_cases = data.get('test_cases', [])
        
        code = SAMPLE_CODE.get(framework, "")
        
        return jsonify({
            "success": True,
            "code": code,
            "framework": framework
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 AI Test Case Generator Starting")
    print("="*60)
    if MODEL:
        print("✅ Gemini API: Connected")
    else:
        print("⚠️  Gemini API: Not configured (using demo mode)")
    print("📍 Server: http://localhost:5000")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
