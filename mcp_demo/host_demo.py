"""
THE FULL ROUTE:  Prompt -> Host -> LLM -> Client -> Server -> Client -> LLM -> Answer
------------------------------------------------------------------------------------
To run without an API key, a simple "FakeLLM" stands in for the model.
In a real project you call the Claude / GPT API instead (see the note at the bottom).
Run:  python host_demo.py
"""
import asyncio
import json
import re

from mcp import Client
from mcp.client.stdio import StdioServerParameters


class FakeLLM:
    """Stands in for the model: picks a tool from the prompt and the tool list."""

    def choose_tool(self, prompt: str, tools: list) -> dict | None:
        text = prompt.lower()
        if m := re.search(r"\b(s\d{3})\b", text):
            return {"name": "get_student", "arguments": {"student_id": m.group(1).upper()}}
        if "weather" in text:
            city = next((c for c in ["tashkent", "samarkand", "bukhara"] if c in text), "tashkent")
            return {"name": "get_weather", "arguments": {"city": city}}
        if m := re.search(r"\b([a-z]{2}-\d{2})\b", text):
            return {"name": "average_grade", "arguments": {"group": m.group(1).upper()}}
        return None  # no tool needed

    def answer(self, prompt: str, tool_result: str | None) -> str:
        if tool_result is None:
            return "No tool needed, I can answer this myself."
        return f"According to the data: {tool_result}"


def step(n: int, who: str, msg: str) -> None:
    print(f"[{n}] {who:<8} | {msg}")


async def handle(prompt: str, client: Client, llm: FakeLLM) -> None:
    print("=" * 78)
    step(1, "USER", prompt)

    # The host gets the tool list from the server and gives it to the LLM
    tools = (await client.list_tools()).tools
    step(2, "HOST", f"gave the LLM {len(tools)} tool descriptions: {[t.name for t in tools]}")

    # The LLM decides which tool is needed
    call = llm.choose_tool(prompt, tools)
    if call is None:
        step(3, "LLM", "no tool needed")
        step(4, "ANSWER", llm.answer(prompt, None))
        return
    step(3, "LLM", f"chose a tool -> {call['name']}({call['arguments']})")

    # The client sends the request to the server as JSON-RPC
    rpc = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": call}
    step(4, "CLIENT", "-> SERVER " + json.dumps(rpc))

    result = await client.call_tool(call["name"], call["arguments"])
    text = result.content[0].text
    step(5, "SERVER", f"-> CLIENT  result: {text!r}  (isError={result.is_error})")

    # The result goes back to the LLM, which writes the final answer
    step(6, "LLM", "read the result and wrote the final answer")
    step(7, "ANSWER", llm.answer(prompt, text))


async def main():
    server = StdioServerParameters(command="python", args=["server.py"])
    llm = FakeLLM()
    async with Client(server) as client:
        for prompt in [
            "What is the grade of student S002?",
            "What's the weather in Samarkand?",
            "What is the average grade of group AI-21?",
            "What does MCP stand for?",
        ]:
            await handle(prompt, client, llm)


if __name__ == "__main__":
    asyncio.run(main())

# ---------------------------------------------------------------------------
# WITH A REAL LLM (Claude API) — instead of FakeLLM.choose_tool:
#
#   import anthropic
#   claude = anthropic.Anthropic()
#   resp = claude.messages.create(
#       model="claude-sonnet-5-5", max_tokens=1024,
#       tools=[{"name": t.name, "description": t.description,
#               "input_schema": t.input_schema} for t in tools],
#       messages=[{"role": "user", "content": prompt}],
#   )
#   for block in resp.content:
#       if block.type == "tool_use":
#           result = await client.call_tool(block.name, block.input)
# ---------------------------------------------------------------------------
