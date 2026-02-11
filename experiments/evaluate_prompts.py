import json
import asyncio
import sys
import os
# Add project root to sys.path to allow imports from app
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from app.core.llm import llm_service
from typing import List

async def evaluate_dataset(dataset_path: str):
    print(f"Loading dataset from {dataset_path}...")
    with open(dataset_path, "r") as f:
        test_cases = json.load(f)

    results = []
    print(f"Running evaluation on {len(test_cases)} test cases...\n")

    for case in test_cases:
        text = case["input"]
        expected = case["expected_violation"]
        
        print(f"Testing: '{text[:50]}...'")
        
        # Call the actual LLM service logic
        try:
            report = await llm_service.audit_content(text)
            
            # Simple heuristic matching for demo purposes
            # In a real system we'd use embedding similarity or another LLM as judge
            detected = "None"
            if not report.is_compliant and report.issues:
                detected = report.issues[0].category
            
            # Allow fuzzy matching for demo
            pass_test = False
            if expected == "None" and report.is_compliant:
                pass_test = True
            elif expected != "None" and not report.is_compliant:
                # Check if expected violation is in the detected category string
                if any(expected.lower() in issue.category.lower() for issue in report.issues):
                    pass_test = True
            
            results.append({
                "input": text,
                "expected": expected,
                "detected": detected,
                "pass": pass_test
            })
            print(f"  -> Result: {'PASS' if pass_test else 'FAIL'} (Expected: {expected}, Got: {detected})\n")
            
        except Exception as e:
            print(f"  -> Error: {e}")
            results.append({"input": text, "error": str(e), "pass": False})

    # Summary
    passed_count = sum(1 for r in results if r.get("pass"))
    print(f"Evaluation Complete: {passed_count}/{len(test_cases)} passed.")

if __name__ == "__main__":
    # Because we are running this as a script, we need to handle the async loop
    asyncio.run(evaluate_dataset("experiments/datasets/compliance_test_cases.json"))
