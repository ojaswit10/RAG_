import json

import chromadb
from dotenv import load_dotenv
from groq import BadRequestError, Groq
from pydantic import BaseModel, ValidationError

load_dotenv()                      # reads .env and loads GROQ_API_KEY
llm = Groq()                       # finds GROQ_API_KEY by itself

collection = chromadb.PersistentClient(path="chroma_db").get_collection("runbooks")

MAX_DISTANCE = 0.75                # further than this = not relevant
NO_RUNBOOK = "I don't have a runbook for this."


class Diagnosis(BaseModel):        # the exact shape we demand from the LLM
    covered: bool                  # do the runbooks cover this problem?
    source: str                    # which runbook it used, "" if none
    cause: str
    checks: list[str]
    fix: str


SYSTEM = (
    "You are a Kubernetes troubleshooting assistant. "
    "Use only the runbooks provided, never your own knowledge. "
    "If they do not cover the problem, set covered to false and leave the other fields empty. "
    "Reply with one JSON object matching this schema:\n"
    + json.dumps(Diagnosis.model_json_schema())
)


def retrieve(question, k=2):
    result = collection.query(query_texts=[question], n_results=k)
    distances = result["distances"][0]
    print("distances:", [round(d, 2) for d in distances])
    rows = zip(result["ids"][0], result["documents"][0], distances)
    return {name: doc for name, doc, dist in rows if dist <= MAX_DISTANCE}


def diagnose(question, max_tries=3):
    runbooks = retrieve(question)
    if not runbooks:
        return None

    context = "\n\n".join(f"[{name}]\n{doc}" for name, doc in runbooks.items())
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Runbooks:\n\n{context}\n\nProblem: {question}"},
    ]

    for attempt in range(1, max_tries + 1):
        try:
            response = llm.chat.completions.create(
                model="openai/gpt-oss-120b",
                temperature=0,
                response_format={"type": "json_object"},   # JSON mode, as in Formify
                messages=messages,
            )
            text = response.choices[0].message.content
            result = Diagnosis.model_validate_json(text)   # parse AND check the shape
        except BadRequestError as error:                   # Groq rejected the request or its JSON
            print(f"try {attempt}: Groq returned 400: {error}")
            continue
        except ValidationError as error:                   # JSON came back in the wrong shape
            print(f"try {attempt}: wrong shape, asking again")
            messages.append({"role": "assistant", "content": text})
            messages.append({"role": "user", "content": f"Fix these errors:\n{error}"})
            continue

        if not result.covered or result.source not in runbooks:
            return None                                    # our code decides, not the LLM's text
        return result

    raise RuntimeError("No valid diagnosis after retries")


if __name__ == "__main__":
    while True:
        question = input("\nProblem (or 'exit'): ")
        if question == "exit":
            break
        result = diagnose(question)
        print(result.model_dump_json(indent=2) if result else NO_RUNBOOK)