# Castor AI Reconciliation Agent

Sistema de agentes autónomos para conciliación de datos entre facturas de logística y un ERP, construido con LangGraph, LangChain y FastAPI.

## Stack

- **Python 3.12** + pyproject.toml
- **LangGraph** - Orquestación multi-agente con ReAct
- **LangChain** - Abstracciones LLM y tools
- **ChromaDB** - Vector store para RAG
- **FastAPI** + SSE - API con streaming
- **Terraform** - Infraestructura Azure

## Quick Start

```bash
# Instalar dependencias
make install

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tu API key

# Levantar servidor
make dev

# Ejecutar tests
make test
```

## API

### POST /api/v1/query
```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"prompt": "¿Por qué hay discrepancia en envío #4402?"}'
```

### POST /api/v1/query/stream
```bash
curl -X POST http://localhost:8000/api/v1/query/stream \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Check tax for order 4404"}'
```

## Architecture

Ver [ARCHITECTURE.md](ARCHITECTURE.md) para diagramas detallados.

### Hexagonal Architecture
- `domain/` - Entidades puras, lógica de negocio, ports (ABCs)
- `adapters/` - Implementaciones concretas (ERP mock, LLM, ChromaDB)
- `agent/` - LangGraph StateGraph con ciclo ReAct
- `rag/` - Pipeline RAG con indexación y retrieval
- `security/` - Middleware, guardrails, PII scrubbing
- `api/` - FastAPI routes, schemas, streaming SSE

### Agent Flow
```
User Query → Middleware (injection check) → Reason → Tools → Reason → ... → Guardrail → Response
```

## Tests

```bash
make test          # Unit + integration tests
make test-unit     # Only unit tests
make eval          # Ragas evaluation (requires LLM)
make lint          # Ruff + mypy
```

## Documentation

- [Parte 1: Arquitectura](docs/part1_architecture.md)
- [Parte 1: LLMOps](docs/part1_llmops.md)
- [Parte 4: Incident - Model Drift](docs/part4_incident_drift.md)
- [Parte 4: Incident - Latencia](docs/part4_latency.md)
