import json

from dotenv import load_dotenv
from groq import Groq

from tools import describe_pod, previous_logs

load_dotenv()
llm = Groq()

# name -> the real Python function
FUNCTIONS = {"describe_pod": describe_pod, "previous_logs": previous_logs}


def tool(name, description):       # the "menu card" the LLM reads
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {"name": {"type": "string", "description": "pod name"}},
                "required": ["name"],
            },
        },
    }


TOOLS = [
    tool("describe_pod", "Get a pod's status, restarts, exit code and events"),
    tool("previous_logs", "Get logs of a crashed container. Only works if restarts > 0"),
]


def ask(question, max_steps=5):
    messages = [
        {"role": "system", "content": "You investigate Kubernetes pods. Use the tools to collect evidence, then give the cause in two sentences."},
        {"role": "user", "content": question},
    ]
    for step in range(1, max_steps + 1):
        response = llm.chat.completions.create(
            model="openai/gpt-oss-120b", temperature=0, tools=TOOLS, messages=messages
        )
        message = response.choices[0].message

        if not message.tool_calls:             # no tool wanted = it's ready to answer
            return message.content

        messages.append(message.model_dump(include={"role", "content", "tool_calls"}, exclude_none=True))
        for call in message.tool_calls:
            args = json.loads(call.function.arguments)          # '{"name": "web"}' -> dict
            print(f"step {step}: LLM asked for {call.function.name}({args})")
            result = FUNCTIONS[call.function.name](**args)      # WE run it, not the LLM
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    return "Stopped: too many steps"


if __name__ == "__main__":
    print(ask("Why is orders-api failing?"))
    print()
    print(ask("Why is report-job not starting?"))