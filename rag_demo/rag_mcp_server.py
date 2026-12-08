"""
MCP + RAG together: expose RAG search as an MCP tool.
Now any MCP host (Claude Desktop, an IDE, your own app) can search the documents.
"""
from mcp.server.mcpserver import MCPServer

from chunking import SAMPLE
from rag_demo import VectorStore

mcp = MCPServer("rag-server")
store = VectorStore()
store.add_documents(SAMPLE)          # indexed when the server starts


@mcp.tool()
def search_docs(query: str, k: int = 2) -> str:
    """Returns the k chunks of the university rules that best match."""
    hits = store.search(query, k=k)
    return "\n".join(f"[{score:.2f}] {chunk}" for score, chunk in hits)


if __name__ == "__main__":
    mcp.run()
