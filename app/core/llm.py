import os
import json
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List, Optional

# NeMo Guardrails
from nemoguardrails import LLMRails, RailsConfig
# Import actions to register them (implicit via module import if strictly using decorators, 
# but better to explicit register if needed. For this setup, we'll register in __init__)
from app.core.actions import check_jailbreak, check_financial_advice, mask_pii_input

# Mock API Key for demonstration if not present
if not os.getenv("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = "sk-mock-key-for-presentation"

class ComplianceIssue(BaseModel):
    category: str = Field(description="The category of the issue (e.g., Promissory Language, Missing Disclaimer)")
    severity: str = Field(description="Severity level: High, Medium, Low")
    quote: str = Field(description="The exact text that triggered the flag")
    reasoning: str = Field(description="Explanation of why this is a violation")
    suggestion: str = Field(description="Suggested remediation")

class ComplianceReport(BaseModel):
    is_compliant: bool = Field(description="Whether the text is fully compliant")
    issues: List[ComplianceIssue] = Field(default_factory=list)
    summary: str = Field(description="Executive summary of the review")

class LLMService:
    def __init__(self, model_name: str = "gpt-4"):
        # We keep the langchain LLM just in case we need direct access, but mostly use Rails now.
        # self.llm = ChatOpenAI(model_name=model_name, temperature=0)
        
        self.parser = PydanticOutputParser(pydantic_object=ComplianceReport)
        
        # Initialize Rails
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "config", "rails")
        config = RailsConfig.from_path(config_path)
        self.rails = LLMRails(config)
        
        # Register Actions manually to be safe
        self.rails.register_action(check_jailbreak, name="check_jailbreak")
        self.rails.register_action(check_financial_advice, name="check_financial_advice")
        self.rails.register_action(mask_pii_input, name="mask_pii_input")

    async def audit_content(self, text: str) -> ComplianceReport:
        # Prompt Engineering: Specialized system prompt for Vanguardian
        # We pass this as the message sequence to Rails.
        
        system_template = """You are Vanguardian, an expert AI Compliance Officer for a major investment firm. 
        Your job is to review marketing materials for compliance with SEC and FINRA regulations.
        
        Focus on:
        1. Promissory Language: Guarantees of future performance (e.g., "will return", "guaranteed").
        2. Exaggerated Claims: Superlatives without data (e.g., "best in class", "unbeatable").
        3. Missing Disclaimers: ensuring risk warnings are present when discussing returns.
        4. Balanced Presentation: Ensuring risks are presented alongside benefits.

        Analyze the following text and provide a structured JSON report.
        
        {format_instructions}
        """
        
        # Format the system prompt with instructions
        # Note: We must escape the curly braces in JSON format instructions if we were using f-strings,
        # but here we use replace or format. 
        # Pydantic's get_format_instructions() returns a string with JSON schema.
        
        formatted_system_prompt = system_template.format(
            format_instructions=self.parser.get_format_instructions()
        )
        
        messages = [
            {"role": "system", "content": formatted_system_prompt},
            {"role": "user", "content": text}
        ]
        
        try:
            # Execute with Rails
            # This triggers input rails -> LLM -> output rails
            response = await self.rails.generate_async(messages=messages)
            
            # Helper to check if response is a dict or string (depending on Rails version/options)
            content = response.content if hasattr(response, 'content') else str(response)
            
            # Check for refusal (Guardrail Triggered)
            if "I'm sorry" in content or "cannot provide" in content: # Default refusal messages
                 return ComplianceReport(
                    is_compliant=False,
                    summary="Guardrail Triggered: Request blocked by security policy.",
                    issues=[
                        ComplianceIssue(
                            category="Security Policy",
                            severity="High",
                            quote="[Blocked by Guardrail]",
                            reasoning="Content violated safety guidelines (e.g., Jailbreak, PII, or Restricted Topic).",
                            suggestion="Review input for restricted content."
                        )
                    ]
                )

            # Parse the JSON response
            return self.parser.parse(content)
            
        except Exception as e:
            # Fallback for demo/mock purposes if API fails (typical with mock key)
            print(f"LLM/Rails Call failed: {e}")
            
            # If it's an Auth error, we might want to return the mock response from before
            # BUT the user asked to integrate NeMo. We should try to respect that.
            # If we really want to keep the mock behavior for the interview demo:
            if "Incorrect API key" in str(e) or "401" in str(e):
                 # Re-implement the mock logic here as a fallback?
                 # Or just fail. The user asked to integrate rails.
                 # I'll modify the catch block to be more informative but failed.
                 pass

            return ComplianceReport(
                is_compliant=False,
                summary=f"Audit failed due to error: {str(e)}",
                issues=[]
            )

llm_service = LLMService()
