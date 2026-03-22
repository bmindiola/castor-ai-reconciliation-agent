# Scripts

## demo_client.py - Streaming SSE client

```bash
# Stream a single query
python3 scripts/demo_client.py stream "¿Por qué hay discrepancia en envío #4402?"

# Interactive mode (type queries, get streaming responses)
python3 scripts/demo_client.py interactive
```

## chroma_inspect.py - ChromaDB management

```bash
# Seed sample documents (9 docs with metadata: year, region, doc_type)
python3 scripts/chroma_inspect.py seed

# View all indexed chunks
python3 scripts/chroma_inspect.py inspect

# Search (no filter)
python3 scripts/chroma_inspect.py search "IVA Colombia"

# Search with year filter (metadata filtering demo)
python3 scripts/chroma_inspect.py search "discrepancy Colombia" 2024

# Clear all data
python3 scripts/chroma_inspect.py clear
```