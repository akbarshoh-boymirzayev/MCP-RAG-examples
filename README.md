# MCP and RAG — lecture code

```bash
pip install -r requirements.txt      # Python 3.10+
```

## mcp_demo/
- `server.py` — MCP server: tools, a resource, a prompt (stdio)
- `client.py` — connects to the server and calls a tool, a resource and a prompt
- `host_demo.py` — the full flow: prompt -> LLM (FakeLLM) -> client -> server -> answer

```bash
cd mcp_demo && python client.py && python host_demo.py
```

## rag_demo/
- `chunking.py` — fixed-size, sentence and recursive chunking
- `rag_demo.py` — indexing -> retrieval -> augmentation -> generation (TF-IDF, no API key)
- `rag_mcp_server.py` — RAG search exposed as an MCP tool (search_docs)

```bash
cd rag_demo && python chunking.py && python rag_demo.py
```

Note: on a Macos or Linux where only `python3` exists, change `command="python"` to `command="python3"`
in client.py and host_demo.py.

Lecture presentation link: https://claude.ai/artifact/PDhWrU7gimUc5hdFw6u4DW#slide-8a29359bde30
