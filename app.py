"""
Flask Web Application for AI Test Case Generator
Provides REST API and Web UI for test case generation
"""
import sys
import json
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.utils.config import Config
from src.utils.logger import setup_logger
from src.workflows.graph import TestCaseGenerationGraph
from src.workflows.integrations import TestFramework, TestFrameworkIntegrator

logger = setup_logger(__name__)

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Global graph instance
graph = None

def init_graph():
    """Initialize the test case generation graph"""
    global graph
    try:
        Config.validate()
        graph = TestCaseGenerationGraph()
        logger.info("Test Case Generation Graph initialized")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize graph: {e}")
        return False

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "AI Test Case Generator",
        "version": "1.0.0"
    })

@app.route('/api/generate', methods=['POST'])
def generate_tests():
    """
    Generate test cases
    
    Request JSON:
    {
        "requirement": "Test requirement description",
        "code_snippet": "Optional code snippet",
        "context": "Optional context",
        "framework": "pytest"  # Optional: pytest, unittest, behave, jest
    }
    
    Response JSON:
    {
        "success": true,
        "test_cases": [...],
        "count": 5,
        "messages": [...]
    }
    """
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
        
        logger.info(f"Generating test cases for: {requirement[:50]}...")
        
        # Execute workflow
        result = graph.execute(
            requirement=requirement,
            code_snippet=code_snippet,
            context=context
        )
        
        # Format test cases
        test_cases = [
            {
                "id": tc.id,
                "name": tc.name,
                "description": tc.description,
                "inputs": tc.inputs,
                "expected_output": str(tc.expected_output),
                "assertion": tc.assertion,
                "edge_cases": tc.edge_cases,
                "priority": tc.priority,
                "tags": tc.tags
            }
            for tc in result.test_cases
        ]
        
        # Optionally generate code for the selected framework
        code = None
        if framework in ['pytest', 'unittest', 'behave', 'jest']:
            try:
                tf = TestFramework[framework.upper()]
                code = TestFrameworkIntegrator.export_to_framework(
                    test_cases=result.test_cases,
                    framework=tf
                )
            except Exception as e:
                logger.warning(f"Failed to generate {framework} code: {e}")
        
        response = {
            "success": True,
            "count": len(test_cases),
            "test_cases": test_cases,
            "code": code,
            "framework": framework,
            "validation": result.validation_results or {},
            "messages": result.messages[-3:] if result.messages else []  # Last 3 messages
        }
        
        logger.info(f"Successfully generated {len(test_cases)} test cases")
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"Error generating test cases: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/frameworks', methods=['GET'])
def get_frameworks():
    """Get available test frameworks"""
    return jsonify({
        "frameworks": ["pytest", "unittest", "behave", "jest"]
    })

@app.route('/api/examples', methods=['GET'])
def get_examples():
    """Get example requirements"""
    examples = [
        {
            "name": "Email Validation",
            "requirement": """Create test cases for a function that validates email addresses:
- Contains @ symbol
- Has domain after @
- No spaces
- 5-254 characters
- Case insensitive""",
            "code_snippet": """import re
def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, str(email).lower()))"""
        },
        {
            "name": "List Processing",
            "requirement": """Test a function that removes duplicates from a list while preserving order:
- Handles empty lists
- Preserves original order
- Works with mixed types (strings, numbers)
- Handles None values
- Performance with large lists""",
            "code_snippet": """def remove_duplicates(items):
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result"""
        },
        {
            "name": "API Login Endpoint",
            "requirement": """Create comprehensive test cases for a REST API endpoint:
POST /api/users - Create new user
- Valid user creation with all fields
- Missing required fields (name, email)
- Duplicate email handling
- Invalid email format
- Empty body handling
- SQL injection attempts
- Very long input strings""",
            "code_snippet": None
        }
    ]
    return jsonify({"examples": examples})

@app.route('/api/export/<framework>', methods=['POST'])
def export_code(framework):
    """
    Export test cases to specific framework
    
    Request JSON:
    {
        "test_cases": [...]  # Array of test case objects
    }
    """
    try:
        data = request.json
        test_cases_data = data.get('test_cases', [])
        
        if not test_cases_data:
            return jsonify({
                "success": False,
                "error": "Test cases required"
            }), 400
        
        # Convert dict to TestCase objects
        from src.workflows.state import TestCase
        test_cases = [
            TestCase(
                id=tc.get('id'),
                name=tc.get('name'),
                description=tc.get('description'),
                inputs=tc.get('inputs', {}),
                expected_output=tc.get('expected_output'),
                assertion=tc.get('assertion'),
                edge_cases=tc.get('edge_cases', []),
                priority=tc.get('priority', 'medium'),
                tags=tc.get('tags', [])
            )
            for tc in test_cases_data
        ]
        
        # Generate code
        tf = TestFramework[framework.upper()]
        code = TestFrameworkIntegrator.export_to_framework(
            test_cases=test_cases,
            framework=tf
        )
        
        return jsonify({
            "success": True,
            "code": code,
            "framework": framework
        }), 200
        
    except Exception as e:
        logger.error(f"Error exporting to {framework}: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    # Initialize graph
    if not init_graph():
        print("Failed to initialize application")
        sys.exit(1)
    
    # Run Flask app
    print("\n" + "="*80)
    print("AI Test Case Generator - Web Interface")
    print("="*80)
    print("\n🌐 Open your browser and go to: http://localhost:5000")
    print("📊 API Documentation: http://localhost:5000/api/health")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False  # Prevent graph reinitialization
    )
