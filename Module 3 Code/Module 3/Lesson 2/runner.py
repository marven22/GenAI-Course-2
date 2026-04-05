# main.py

from intent import interpret_input
from constraints import extract_constraints
from reasoning import reason, generate_response
from llm_utils import api_key
from policies import handle_policy_lookup, build_policy_collection

state = {
    "credits": None,
    "scholarship_gpa_requirement": None,
    "job_hours": None
}

def update_state(current_state, extracted):
    for key in current_state:
        if key in extracted and extracted[key] is not None:
            current_state[key] = extracted[key]

    return current_state

def process_message(message, current_state, collection):

    intent = interpret_input(message)
    print(f"Intent: {intent}")

    if intent == "policy_lookup":
        response = handle_policy_lookup(message, collection, k=2)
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



collection = build_policy_collection(api_key, mode="manual")

# Example run
state = process_message(
    "I am taking 20 credits. One policy limits work to 7 hours and another to 15 hours. Which applies to me?",
    state, collection)