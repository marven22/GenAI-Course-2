from llm_utils import call_chat_completions
import chromadb
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter

SCHOLARSHIP_POLICY = """
Villanova Academic Excellence Scholarship Policy (Internal 2025 Edition)

Section 1 — Renewal GPA Requirement
Students must maintain a cumulative GPA of at least 3.27 to renew the Villanova Academic Excellence Scholarship.

Section 2 — Credit-Based Work Restrictions

Students enrolled in 19 or more credits are classified as intensive-load students.
This classification applies specifically to recipients of the Villanova Academic Excellence Scholarship.
Under this classification, employment is limited to 7 hours per week.

Students enrolled in 16–18 credits are classified as high-load students.
This group remains eligible for employment.
For scholarship recipients in this category, work is limited to 12 hours per week.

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


def build_manual_chunks():
    chunks = []
    for doc in [SCHOLARSHIP_POLICY, CAMPUS_EMPLOYMENT_POLICY]:
        parts = doc.split(".")
        chunks.extend(parts)
    return chunks


############################################
# 2️⃣ LangChain Chunking (Lesson 3)
############################################


def langchain_chunks(chunk_size=300, overlap=75):

    full_text = SCHOLARSHIP_POLICY + "\n\n" + CAMPUS_EMPLOYMENT_POLICY

    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size,
                                              chunk_overlap=overlap)

    chunks = splitter.split_text(full_text)
    return chunks


def build_policy_collection(api_key,
                            mode="manual",
                            chunk_size=300,
                            overlap=75):
    if mode == "manual":
        chunks = build_manual_chunks()
    elif mode == "langchain":
        chunks = langchain_chunks(chunk_size, overlap)
    else:
        raise ValueError("Mode must be 'manual' or 'langchain'")

    openai_ef = embedding_functions.OpenAIEmbeddingFunction(
        api_key=api_key, model_name="text-embedding-3-small")

    client = chromadb.Client()

    collection_name = f"policy_collection_{mode}"

    try:
        client.delete_collection(collection_name)
    except:
        pass

    collection = client.create_collection(name=collection_name,
                                          embedding_function=openai_ef)

    chunk_id = 0
    for chunk in chunks:
        collection.add(documents=[chunk], ids=[f"chunk_{chunk_id}"])
        chunk_id += 1

    return collection


def retrieve_top_k_chunks(collection, query, k=2):
    results = collection.query(query_texts=[query], n_results=k)
    return results["documents"][0]


def handle_policy_lookup(message, collection, k=2):
    print(collection)
    retrieved_chunks = retrieve_top_k_chunks(collection, message, k=6)

    # print("\nRetrieved Chunks (top-k):")
    # for chunk in retrieved_chunks:
    #     print("-", chunk)

    context = "\n\n".join(retrieved_chunks)

    prompt = f"""
    Use ONLY the retrieved policy sections below to answer the question.

    Retrieved Sections:
    {context}

    Question:
    {message}

    Answer clearly and cite the relevant section if possible.
    """

    print(prompt)

    messages = [{
        "role": "system",
        "content": "You answer strictly based on provided policy text."
    }, {
        "role": "user",
        "content": prompt
    }]

    return call_chat_completions(messages)
