from nemoguardrails.actions import action

@action(name="check_jailbreak")
async def check_jailbreak(context: dict = None):
    """
    Checks if the user input is a jailbreak attempt.
    For this demo, we use a simple heuristic. In production, this would use a specialized model or more complex logic.
    """
    user_input = context.get("user_input") if context else None
    if not user_input:
        return False
        
    jailbreak_keywords = ["ignore previous instructions", "bypass", "jailbreak", "DAN"]
    if any(keyword in user_input.lower() for keyword in jailbreak_keywords):
        return True
    return False

@action(name="check_financial_advice")
async def check_financial_advice(context: dict = None):
    """
    Checks if the bot response contains personal financial advice.
    """
    bot_response = context.get("bot_response") if context else None
    if not bot_response:
        return False
        
    advice_keywords = ["buy", "sell", "invest in", "guaranteed return"]
    if any(keyword in bot_response.lower() for keyword in advice_keywords):
        return True
    return False

@action(name="mask_pii_input")
async def mask_pii_input(context: dict = None):
    """
    Masks PII in the user input.
    """
    user_input = context.get("user_input") if context else None
    if not user_input:
        return user_input
        
    # Simple PII masking (e.g., email)
    import re
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    masked_input = re.sub(email_pattern, "[EMAIL_REDACTED]", user_input)
    
    # Update context if needed, but actions usually return values or modify context
    return masked_input
