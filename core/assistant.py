import ollama
import yaml

from core.prompt import SYSTEM_PROMPT
from core.tools import TOOLS

config = yaml.safe_load(open("config.yaml")) or {}
OLLAMA_HOST = config.get("ollama", {}).get("host", "http://localhost:11434")
OLLAMA_MODEL = config.get("ollama", {}).get("model", "llama3.1")

_client = ollama.Client(host=OLLAMA_HOST)
_tools_by_name = {tool.__name__: tool for tool in TOOLS}


def ask(user_text: str) -> str:
    """
    Send the user's transcribed question to the local LLM and return its
    reply, letting the model call tools (e.g. get_health_summary) as needed.
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]

    response = _client.chat(model=OLLAMA_MODEL, messages=messages, tools=TOOLS)

    if response.message.tool_calls:
        messages.append(response.message)
        for tool_call in response.message.tool_calls:
            tool = _tools_by_name.get(tool_call.function.name)
            result = (
                tool(**tool_call.function.arguments)
                if tool
                else f"Unknown tool: {tool_call.function.name}"
            )
            messages.append({
                "role": "tool",
                "content": str(result),
                "tool_name": tool_call.function.name,
            })

        response = _client.chat(model=OLLAMA_MODEL, messages=messages, tools=TOOLS)

    return response.message.content


if __name__ == "__main__":
    import sys

    question = " ".join(sys.argv[1:]) or "What's my resting heart rate today?"
    print(ask(question))
