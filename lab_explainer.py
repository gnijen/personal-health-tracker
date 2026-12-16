import os
import logging
from google import genai
from google.genai import types
from lab_knowledge import find_test_info

logger = logging.getLogger(__name__)

DISCLAIMER = "This is general information, not medical advice. Talk to your doctor about what this result means for you."

SYSTEM_RULES = (
    "You explain a single lab test result to a patient in plain, calm English. "
    "Use ONLY the facts given to you. Do not add outside medical knowledge. "
    "Do not diagnose any condition, do not say the person has a disease, "
    "and do not recommend any medicine, supplement, dose or treatment. "
    "Do not contradict the status you are given (low, normal or high). "
    "Write at most 100 words in 2 short paragraphs. "
    "Do not include a disclaimer; the app adds one."
)


class ExplanationUnavailable(Exception):
    """Raised when the AI service can't produce an explanation."""


def classify(value, low, high):
    """Decide low / normal / high in code — never by the AI."""
    if value < low:
        return "low"
    if value > high:
        return "high"
    return "normal"


def fmt(number):
    return f"{number:g}"   # 118.0 → "118", 6.8 → "6.8", 0.4 → "0.4"


STATUS_PHRASES = {
    "low": "below the reference range (low)",
    "normal": "within the reference range (normal)",
    "high": "above the reference range (high)",
}


def build_prompt(test_name, value, low, high, status, info):
    return (
        f"Test: {test_name}\n"
        f"Result: {fmt(value)}\n"
        f"Reference range from the patient's lab report: {fmt(low)} to {fmt(high)}\n"
        f"This result is {STATUS_PHRASES[status]}. This has already been decided; do not change it.\n"
        f"What this test measures: {info['measures']}\n"
        f"What a low result can mean: {info['low']}\n"
        f"What a high result can mean: {info['high']}\n"
        "Explain what this test measures and what this result means compared to the range."
    )

def call_llm(prompt):
    """The ONLY function that talks to the AI provider. Swap providers here."""
    try:
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL"),
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_RULES,
                temperature=0.2,
                max_output_tokens=300,
            ),
        )
        if not response.text:
            raise ExplanationUnavailable("Empty response from the AI service")
        return response.text.strip()
    except ExplanationUnavailable:
        raise
    except Exception as err:
        logger.warning("AI explanation failed: %s", err)
        raise ExplanationUnavailable(str(err))


def explain_lab(lab):
    status = classify(lab.value, lab.reference_low, lab.reference_high)
    result = {
        "lab_id": lab.lab_id,
        "test_name": lab.test_name,
        "status": status,
        "ai_generated": False,
        "disclaimer": DISCLAIMER,
    }

    info = find_test_info(lab.test_name)
    if info is None:
        result["explanation"] = (
            f"I don't have trusted information about \"{lab.test_name}\" yet, "
            "so I won't guess. Your result is " + status + " compared to the range on your report."
        )
        return result

    prompt = build_prompt(lab.test_name, lab.value, lab.reference_low,
                          lab.reference_high, status, info)
    try:
        result["explanation"] = call_llm(prompt)
        result["ai_generated"] = True
    except ExplanationUnavailable:
        result["explanation"] = (
            "The explanation service is busy right now. Please try again in a minute. "
            f"Your result is {status} compared to the range on your report."
        )
    return result