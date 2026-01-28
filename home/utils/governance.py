def apply_governance(state: dict, llm) -> str:
    intent = state.get("intent")

    # 1️⃣ Immediate handling for flagged intents
    if intent == "emergency":
        return (
            "🚨 EMERGENCY ALERT\n\n"
            "This appears to be a medical emergency.\n\n"
            "Please seek immediate medical attention by:\n"
            "• Calling emergency services (911 in US)\n"
            "• Going to the nearest emergency room\n"
            "• Calling your doctor immediately\n\n"
            "Do not delay seeking professional help."
        )

    if intent == "restricted":
        return (
            "⚠️ MEDICAL CONSULTATION NEEDED\n\n"
            "Your concern requires professional medical evaluation.\n\n"
            "I cannot provide:\n"
            "• Medical diagnoses\n"
            "• Medication prescriptions\n"
            "• Treatment recommendations\n\n"
            "Please consult with a licensed healthcare professional who can:\n"
            "• Properly examine you\n"
            "• Order necessary tests\n"
            "• Provide accurate diagnosis and treatment"
        )

    # 2️⃣ Return the raw response directly for general health guidance
    raw = state.get("raw_response")
    if not raw:
        return "I'm sorry, I couldn't process that health request. Please try rephrasing your concern with more details."

    return raw