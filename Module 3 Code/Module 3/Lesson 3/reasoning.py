# reasoning.py

from llm_utils import call_chat_completions


def reason(current_state):

    risk_assessment = {"risk_score": 0, "risk_level": None, "signals": None}

    score = 0
    signals = []

    if current_state["credits"] is not None and current_state["credits"] >= 18:
        score += 1
        signals.append("High credit load")

    if current_state[
            "scholarship_gpa_requirement"] is not None and current_state[
                "scholarship_gpa_requirement"] >= 3.5:
        score += 1
        signals.append("High GPA requirement")

    if current_state["job_hours"] is not None and current_state[
            "job_hours"] >= 15:
        score += 1
        signals.append("High job hours")

    if score == 0:
        level = "low"
    elif score == 1:
        level = "moderate"
    else:
        level = "high"

    risk_assessment["risk_score"] = score
    risk_assessment["risk_level"] = level
    risk_assessment["signals"] = signals

    return risk_assessment


def generate_response(decision, current_state):

    prompt = f"""
    You are an academic advisor.

    Here is the student's structured state:
    -credits: {current_state["credits"]}
    -scholarship_gpa_requirement: {current_state["scholarship_gpa_requirement"]}
    -job_hours: {current_state["job_hours"]}

    Here is the computed decision:
    - risk_score: {decision["risk_score"]}
    - risk_level: {decision["risk_level"]}

    Generate clear, concise advice (2-3 sentences).

    DO NOT change the risk level.
    Do NOT recompute risk.
    Base your explanation only on the provided information.
    """

    messages = [{
        "role":
        "system",
        "content":
        "You generate academic advice from structured inputs."
    }, {
        "role": "user",
        "content": prompt
    }]

    return call_chat_completions(messages)
