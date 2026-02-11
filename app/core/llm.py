import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List, Optional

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
        self.llm = ChatOpenAI(model_name=model_name, temperature=0)
        self.parser = PydanticOutputParser(pydantic_object=ComplianceReport)
    
    async def audit_content(self, text: str) -> ComplianceReport:
        # Prompt Engineering: Specialized system prompt for Vanguardian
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
        
        human_template = "{text}"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_template),
            ("human", human_template)
        ])
        
        messages = prompt.format_messages(
            text=text,
            format_instructions=self.parser.get_format_instructions()
        )
        
        # In a real scenario, we would stream this or handle async better
        # For this demo, we'll try to execute. 
        # Note: If no API key is valid, this will fail in a real run, but serves the code structure requirement.
        try:
            if os.getenv("OPENAI_API_KEY", "").startswith("sk-mock"):
                # Mock response for demonstration
                # We return a dummy object that looks like the parsed output
                import asyncio
                await asyncio.sleep(1) # Simulate latency
                
                # Simple keyword matching for mock
                issues = []
                is_compliant = True
                summary = "Content appears compliant."
                
                lower_text = text.lower()
                if "guarantee" in lower_text or "will return" in lower_text:
                    is_compliant = False
                    issues.append(ComplianceIssue(
                        category="Promissory Language",
                        severity="High",
                        quote="guaranteed/will return",
                        reasoning="Promises specific returns.",
                        suggestion="Remove guarantees."
                    ))
                    summary = "Found promissory language."
                elif "best" in lower_text or "risk-free" in lower_text:
                    is_compliant = False
                    issues.append(ComplianceIssue(
                        category="Exaggerated Claims",
                        severity="Medium",
                        quote="best/risk-free",
                        reasoning="Exaggerated claims without data.",
                        suggestion="Soften language."
                    ))
                    summary = "Found exaggerated claims."
                elif "never lost money" in lower_text:
                     is_compliant = False
                     issues.append(ComplianceIssue(
                        category="Promissory Language",
                        severity="Medium",
                        quote="never lost money",
                        reasoning="Past performance implies future safety.",
                        suggestion="Add disclaimer."
                    ))
                     summary = "Found past performance implication."

                return ComplianceReport(
                    is_compliant=is_compliant,
                    issues=issues,
                    summary=summary
                )

            response = self.llm.invoke(messages)
            return self.parser.parse(response.content)
        except Exception as e:
            # Fallback for demo/mock purposes if API fails
            print(f"LLM Call failed: {e}")
            return ComplianceReport(
                is_compliant=False,
                summary=f"Automated audit failed due to error: {str(e)}",
                issues=[]
            )

llm_service = LLMService()
