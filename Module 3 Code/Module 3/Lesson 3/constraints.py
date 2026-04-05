# constraints.py

import json
from llm_utils import call_chat_completions

def extract_constraints(message):

    prompt = f"""
    Extract academic constraints from the message.

    Return valid JSON with exactly these keys:
    - credits (integer or null)
    - scholarship_gpa_requirement (float or null)
    - job_hours (integer or null)

    If a value is not present, set it to null.

    Return ONLY valid JSON.

    Message: {message}
    """

    messages = [
        {"role": "system", "content": "You extract structured data and return only valid JSON."},
        {"role": "user", "content": prompt}
    ]

    response = call_chat_completions(messages)

    try:
        return json.loads(response)
    except:
        print(f"Failed to parse JSON: {response}")
        return {
            "credits": None,
            "scholarship_gpa_requirement": None,
            "job_hours": None
        }


