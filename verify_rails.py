import os
import asyncio
from app.core.llm import llm_service

# Mock the API key if needed
if not os.getenv("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = "sk-mock-key-for-verify"

async def main():
    print("Testing LLMService initialization...")
    try:
        # Service is already instantiated at module level in app/core/llm.py
        # So importing it triggers __init__
        print("LLMService initialized successfully.")
        
        print("Rails instance:", llm_service.rails)
        
        # Test audit_content (dry run / mock key)
        text = "I guarantee 50% returns!"
        print(f"Auditing text: {text}")
        
        try:
            report = await llm_service.audit_content(text)
            print("Audit Report:", report)
        except Exception as e:
            print(f"Audit failed (expected if API key invalid): {e}")

    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Failed to test LLMService: {e}")

if __name__ == "__main__":
    asyncio.run(main())
