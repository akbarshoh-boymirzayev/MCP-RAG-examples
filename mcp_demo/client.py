"""
MCP CLIENT — connects to the server, lists its capabilities and calls a tool.
Run:  python client.py   (it starts server.py itself as a subprocess)
"""
import asyncio

from mcp import Client
from mcp.client.stdio import StdioServerParameters

server = StdioServerParameters(command="python", args=["server.py"])


async def main():
    async with Client(server) as client:
        # 1) Discovery: what can the server do?
        tools = await client.list_tools()
        print("TOOLS:", [t.name for t in tools.tools])

        resources = await client.list_resources()
        print("RESOURCES:", [str(r.uri) for r in resources.resources])

        prompts = await client.list_prompts()
        print("PROMPTS:", [p.name for p in prompts.prompts])

        # 2) Invocation: call a tool  ->  JSON-RPC "tools/call"
        result = await client.call_tool("get_student", {"student_id": "S001"})
        print("get_student ->", result.content[0].text)

        result = await client.call_tool("average_grade", {"group": "AI-21"})
        print("average_grade ->", result.content[0].text)

        # 3) Read a resource  ->  "resources/read"
        res = await client.read_resource("uni://syllabus")
        print("syllabus ->", res.contents[0].text.replace("\n", " | "))

        # 4) Get a prompt  ->  "prompts/get"
        p = await client.get_prompt("explain_topic", {"topic": "RAG"})
        print("prompt ->", p.messages[0].content.text)


asyncio.run(main())
