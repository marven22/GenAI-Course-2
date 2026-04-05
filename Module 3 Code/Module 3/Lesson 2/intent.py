# intent.py

from llm_utils import call_chat_completions

def interpret_input(message):

    prompt = f"""
    Classify the following message into one of the following categories:
    - general_question
    - provide_constraints
    - request_recommendation
    - policy_lookup
    - other

    Return ONLY the category.

    Message: {message}
    """

    messages = [
        {"role": "system", "content": "You classify user intent."},
        {"role": "user", "content": prompt}
    ]

    return call_chat_completions(messages)