"""
Main entry point for AI Test Case Generator
Demonstrates the complete workflow
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.utils.config import Config
from src.utils.logger import setup_logger
from src.workflows.graph import TestCaseGenerationGraph

logger = setup_logger(__name__)

def main():
    """Main execution function"""
    
    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        print("\nPlease set up your environment:")
        print("1. Copy .env.example to .env")
        print("2. Add your GOOGLE_API_KEY to .env")
        print("3. Run: pip install -r requirements.txt")
        return
    
    # Initialize the graph
    logger.info("Initializing Test Case Generation System...")
    graph = TestCaseGenerationGraph()
    
    # Example requirement
    requirement = """
    Create comprehensive test cases for a function that:
    - Takes a list of integers as input
    - Returns the sum of even numbers in the list
    - Handles empty lists by returning 0
    - Handles None values by ignoring them
    """
    
    code_snippet = """
    def sum_even_numbers(numbers):
        '''Return sum of even numbers in list'''
        if not numbers:
            return 0
        return sum(num for num in numbers if num is not None and num % 2 == 0)
    """
    
    # Execute workflow
    logger.info("Starting test case generation...")
    try:
        result = graph.execute(
            requirement=requirement,
            code_snippet=code_snippet,
            context="Python function testing"
        )
        
        # Display results
        print("\n" + "="*80)
        print("TEST CASE GENERATION RESULTS")
        print("="*80)
        
        print(f"\nGenerated {len(result.test_cases)} Test Cases:")
        print("-" * 80)
        
        for i, tc in enumerate(result.test_cases, 1):
            print(f"\n{i}. {tc.name}")
            print(f"   Description: {tc.description}")
            print(f"   Priority: {tc.priority}")
            print(f"   Inputs: {tc.inputs}")
            print(f"   Expected Output: {tc.expected_output}")
            print(f"   Assertion: {tc.assertion}")
            if tc.edge_cases:
                print(f"   Edge Cases: {', '.join(tc.edge_cases)}")
        
        print("\n" + "-" * 80)
        if result.validation_results:
            print("\nValidation Feedback:")
            print(result.validation_results.get("feedback", "No feedback available"))
        
        print("\n" + "="*80)
        print("Workflow completed successfully!")
        print("="*80)
        
    except Exception as e:
        logger.error(f"Error during execution: {e}")
        print(f"\nError: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
