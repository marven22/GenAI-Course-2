import os
import requests
import json

############################
# External Policy Documents
############################

SCHOLARSHIP_POLICY = """
Villanova University Academic Excellence Scholarship Policy (Internal 2026 Edition)

Section 1 — Renewal GPA Requirement
Students must maintain a cumulative GPA of at least 3.27 to renew the Villanova Academic Excellence Scholarship.

Section 2 — Credit-Based Work Restrictions
Students enrolled in 19 or more credits during a semester may work at most 7 hours per week.
Students enrolled in 16–18 credits may work at most 12 hours per week.

Section 3 — Probation Clause
Students placed on scholarship probation are not permitted to work during the semester until they return to good standing.
"""

CAMPUS_EMPLOYMENT_POLICY = """
Villanova Campus Employment Guidelines

Rule 1 — General Work Limit
Students may work up to 20 hours per week across all campus jobs during the academic semester.

Rule 2 — Academic Advisory for Heavy Credit Loads
Students enrolled in 18 or more credits are strongly advised to limit employment to no more than 15 hours per week in order to maintain academic performance.

Rule 3 — Academic Standing Requirement
Students must remain in good academic standing to be eligible for campus employment.
"""

url = "https://api.openai.com/v1/chat/completions"

api_key = os.environ["OpenAI_Key"]

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}


def call_chat_completions(messages):
  payload = {"model": "gpt-4o-mini", "messages": messages, "temperature": 0.3}
  resp = requests.post(url, headers=headers, json=payload)

  data = resp.json()

  return data["choices"][0]["message"]["content"]


#######################
# Input interpretation
#######################
def interpret_input(message):
  prompt = f"""
    Classify the following message into one of the following categories:
    - general_question
    - provide_constraints
    - request_recommendation
    - policy_lookup
    -other

    Return ONLY the category.

    Message: {message}
    """

  messages = [{
      "role": "system",
      "content": "You classify user intent."
  }, {
      "role": "user",
      "content": prompt
  }]

  return call_chat_completions(messages)


state = {
    "credits": None,
    "scholarship_gpa_requirement": None,
    "job_hours": None
}


#######################
# Constraints extraction
#######################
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

  messages = [{
      "role":
      "system",
      "content":
      "You extract structured data and return only valid JSON."
  }, {
      "role": "user",
      "content": prompt
  }]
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


##################
# Update  State
##################
def update_state(current_state, extracted):
  for key in current_state:
    if key in extracted and extracted[key] is not None:
      current_state[key] = extracted[key]

  return current_state


#######################
# Reasoning
#######################
def reason(current_state):
  risk_assessment = {"risk_score": 0, "risk_level": None, "signals": None}

  score = 0
  signals = []

  if current_state["credits"] is not None and current_state["credits"] >= 18:
    score = score + 1
    signals.append("High credit load")

  if current_state["scholarship_gpa_requirement"] is not None and current_state[
      "scholarship_gpa_requirement"] >= 3.5:
    score = score + 1
    signals.append("High GPA requirement")

  if current_state["job_hours"] is not None and current_state[
      "job_hours"] >= 15:
    score = score + 1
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


############################
# Policy Lookup
############################
def handle_policy_lookup(message, include_both):
  """
    include_both=False  -> only scholarship policy injected
    include_both=True   -> both policies injected (to demonstrate ambiguity)
    """

  if include_both:
    policy_text = CAMPUS_EMPLOYMENT_POLICY + "\n\n" + SCHOLARSHIP_POLICY
  else:
    policy_text = SCHOLARSHIP_POLICY

  prompt = f"""
    Use the policy text below to answer the question.

    Policy Text:
    {policy_text}

    Question:
    {message}

    Answer clearly and cite the relevant section if possible.
    """

  print(f"Prompt: {prompt}")

  messages = [{
      "role": "system",
      "content": "You answer strictly based on provided policy text."
  }, {
      "role": "user",
      "content": prompt
  }]

  return call_chat_completions(messages)


#######################
# Generate Response
#######################
def generate_response(decision, current_state):
  prompt = f"""
    You are an academic advisor.

    Here is the student's structured state:
    -credits: {current_state["credits"]}
    -scholarship_gpa_requirement: {current_state["scholarship_gpa_requirement"]}
    -job_hours: {current_state["job_hours"]}

    Here is the computed decision:
    - risk_score: {decision["risk_score"]}
    - risk_level:    {decision["risk_level"]}

    Generate clear, concise advice (2-3 sentences). 

    DO NOT change the risk level. 
    Do NOT recompute risk.
    Base your explanation only on the provided information.
    """
  messages = [{
      "role": "system",
      "content": "You generate academic advice from structured inputs."
  }, {
      "role": "user",
      "content": prompt
  }]

  return call_chat_completions(messages)


#######################
# Process Message
#######################
def process_message(message, current_state):
  intent = interpret_input(message)
  print(f"Intent: {intent}")

  if intent == "policy_lookup":
    response = handle_policy_lookup(message, include_both=True)
    print(f"Response: {response}")
    return current_state

  elif intent == "provide_constraints":
    extracted = extract_constraints(message)
    print(f"Extracted: {extracted}")

    current_state = update_state(current_state, extracted)
    print(f"State: {current_state}")
    decision = reason(current_state)
    print(f"Decision: {decision}")

  elif intent == "request_recommendation":
    decision = reason(current_state)
    response = generate_response(decision, current_state)
    print(f"Response: {response}")

  else:
    print(f"No action taken for intent: {intent}")

  print(f"State: {current_state}")
  return current_state

state = process_message(
    "I am taking 20 credits. One policy limits work to 7 hours and another to 15 hours. Which applies to me?",
    state
)
