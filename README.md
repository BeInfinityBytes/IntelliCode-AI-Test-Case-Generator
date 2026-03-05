# IntelliCode - AI Test Case Generator

An advanced AI-powered test case generation system leveraging LangGraph for multi-step reasoning workflows and vector memory for context-aware test generation.

## Features

- LangGraph Orchestration: Multi-step reasoning workflow with graph-based orchestration
- Vector Memory: Semantic memory using Chroma for consistent test case generation
- Gemini Integration: Uses Google Gemini free API for intelligent test generation
- Modular Architecture: Scalable, composable workflow components
- Context Management: Maintains conversation history and analysis context
- Edge Case Detection: Intelligent identification of boundary conditions
- Test Strategy Generation: Develops testing strategies before test generation
- Web-based UI: Interactive form for test case generation
- REST API: Endpoints for programmatic access
- Multi-framework Support: Pytest, unittest, behave, and jest

## Overview

IntelliCode is an advanced AI-powered test case generation system that analyzes code requirements and automatically generates comprehensive test cases across multiple testing frameworks. It uses LangGraph for workflow orchestration, Chroma for vector-based memory, and Google Gemini API for intelligent analysis.

## Architecture

The system follows a modular architecture:

```
src/
├── workflows/          # LangGraph workflow orchestration
│   ├── graph.py       # Main workflow graph
│   ├── nodes.py       # Individual workflow nodes
│   ├── state.py       # State definitions
│   └── integrations.py # Framework support
├── memory/            # Memory and context management
│   ├── vector_store.py    # Chroma vector database
│   └── context_manager.py # Conversation context
├── agents/            # AI agents
│   └── llm_agent.py   # Gemini LLM integration
└── utils/             # Utilities
    ├── config.py      # Configuration management
    └── logger.py      # Logging setup
```

### Workflow Steps

1. Analyze Requirement: Parse and understand test requirements
2. Identify Edge Cases: Detect boundary conditions and special cases
3. Generate Strategy: Create comprehensive testing strategy
4. Generate Test Cases: Create actual test cases based on strategy
5. Validate: Validate test case quality and coverage

## Installation

1. Clone the repository:
```bash
git clone https://github.com/BeInfinityBytes/IntelliCode-AI-Test-Case-Generator.git
cd IntelliCode-AI-Test-Case-Generator
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
```bash
# Windows Command Prompt
venv\Scripts\activate

# Windows PowerShell
.\venv\Scripts\Activate.ps1

# macOS/Linux
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Create .env file with your Gemini API key:
```bash
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
# Get free API key from: https://ai.google.dev
```

## Quick Start

1. Start the Flask application:
```bash
python app_simple.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

3. Enter test requirements:
   - Requirement description (required)
   - Code snippet (optional)
   - Additional context (optional)
   - Select testing framework (optional)

4. Click "Generate Test Cases"

5. Review the generated test cases and copy or export the code

## Usage Examples

### Email Validation Tests

Input:
```
Requirement: Create tests for email validation function
Code: def validate_email(email): return '@' in email
Framework: pytest
```

Output: Test cases for valid emails, missing @, empty strings, etc. with complete pytest code.

### List Sorting Tests

Input:
```
Requirement: Test list sorting function handling duplicates
Framework: unittest
```

Output: Test cases for ascending order, empty lists, negative numbers, etc. with complete unittest code.

## API Endpoints

- GET `/` - Serve main web interface
- GET `/api/health` - Health check endpoint
- POST `/api/generate` - Generate test cases
- GET `/api/frameworks` - Get available frameworks
- GET `/api/examples` - Get example requirements
- POST `/api/export/<framework>` - Export to specific framework

## REST API Usage

Request example:
```bash
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "requirement": "Create tests for email validation",
    "code_snippet": "def validate_email(e): return @ in e",
    "context": "User registration form",
    "framework": "pytest"
  }'
```

Response:
```json
{
  "success": true,
  "count": 5,
  "test_cases": [
    {
      "name": "test_valid_email",
      "description": "Test valid emails are accepted",
      "input": "user@example.com",
      "expected_output": "True",
      "priority": "high",
      "test_type": "positive",
      "edge_cases": ["Standard format"]
    }
  ],
  "code": "import pytest\n...",
  "framework": "pytest",
  "validation": {"is_valid": true}
}
```

## Project Structure

```
IntelliCode-AI-Test-Case-Generator/
├── app_simple.py                # Flask web application
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── templates/
│   └── index.html              # Web UI template
├── static/
│   ├── css/
│   │   └── style.css           # Frontend styling
│   └── js/
│       └── main.js             # Frontend logic
└── src/
    ├── agents/
    │   └── llm_agent.py
    ├── memory/
    │   ├── vector_store.py
    │   └── context_manager.py
    ├── workflows/
    │   ├── graph.py
    │   ├── nodes.py
    │   ├── state.py
    │   └── integrations.py
    └── utils/
        ├── config.py
        └── logger.py
```

## Configuration

Environment variables (.env file):

```
GOOGLE_API_KEY=your_api_key_here
CHROMA_DB_PATH=.chroma
LOG_LEVEL=INFO
```

## Features

- Multi-step LangGraph workflow for intelligent test generation
- Vector-based memory with Chroma for semantic search
- Google Gemini API integration for AI-powered analysis
- Web-based user interface
- REST API for programmatic access
- Support for multiple testing frameworks
- Real-time test case generation
- Code export functionality

## Testing

Run the test suite:
```bash
pytest tests/test_suite.py -v
```

## Browser Compatibility

- Chrome/Chromium
- Firefox
- Safari
- Edge

## Performance Notes

- First generation: 10-30 seconds (model loading)
- Subsequent requests: 10-20 seconds
- Requires internet connection for Gemini API

## Troubleshooting

### Port Already in Use
Change port in app_simple.py:
```python
app.run(host='0.0.0.0', port=5001, debug=True)
```

### API Key Error
Verify GOOGLE_API_KEY is set correctly in .env file

### Module Not Found
Reinstall dependencies:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Slow Performance
- Check internet connection
- Ensure sufficient system resources
- First request slower due to model initialization

## Technology Stack

- LangGraph: Workflow orchestration
- Chroma: Vector database
- Google Generative AI: Gemini API
- Flask: Web framework
- Pydantic: Data validation
- Python 3.8+

## Contributing

Contributions are welcome. Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please open an issue on GitHub.

## Acknowledgments

- LangGraph for workflow orchestration
- Chroma for vector database
- Google Generative AI for Gemini API
- Flask for web framework

- [ ] Test case prioritization
- [ ] Mutation testing support
- [ ] Performance benchmarking
- [ ] Web UI for workflow monitoring
- [ ] Parallel test execution
- [ ] Test coverage analysis


