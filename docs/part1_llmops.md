# Parte 1: Estrategia LLMOps

## Pipeline de Evaluación Continua

### Golden Dataset
Se mantiene un dataset de evaluación con pares pregunta-respuesta validados por expertos:
- Mínimo 5 casos cubriendo: discrepancias fiscales, órdenes correctas, búsquedas, consultas multi-idioma
- Cada caso incluye: `question`, `ground_truth`, `expected_tools`, `expected_order_id`

### Métricas con Ragas
- **Faithfulness** (≥ 0.8): ¿La respuesta es fiel a los datos del ERP?
- **Answer Relevancy** (≥ 0.8): ¿La respuesta es relevante a la pregunta?
- **Context Precision**: ¿El RAG recupera los documentos correctos?

### CI/CD Integration
```yaml
# En cada PR:
1. Tests unitarios (dominio, herramientas, guardrails)
2. Tests de integración (API, routing del grafo)
3. Evaluación Ragas contra golden dataset
4. Gate: merge solo si scores ≥ 0.8
```

## Observabilidad

### Tracing con LangSmith
- Traza completa de cada invocación del agente
- Visibilidad de: tokens usados, latencia por nodo, herramientas llamadas
- Identificación de hallucinations y tool errors

### Métricas Operativas
| Métrica | Alerta |
|---------|--------|
| Latencia P95 | > 10s |
| Token usage por request | > 4000 tokens |
| Tool error rate | > 5% |
| Guardrail trigger rate | > 10% (posible ataque) |

### Logging Estructurado
```json
{
  "timestamp": "2024-11-20T10:30:00Z",
  "level": "INFO",
  "event": "agent_invocation",
  "session_id": "abc-123",
  "iterations": 3,
  "tools_used": ["get_erp_data", "calculate_tax_discrepancy"],
  "total_tokens": 2150,
  "latency_ms": 3200
}
```

## Gestión de Modelos

### Model-Agnostic Design
El `LLMPort` ABC permite cambiar de modelo sin tocar el dominio:
- OpenAI GPT-4o (default)
- Azure OpenAI (enterprise)
- Anthropic Claude (futuro)
- Modelos locales via Ollama (desarrollo)

### Estrategia de Fallback
1. Timeout del LLM → retry con exponential backoff
2. 3 reintentos fallidos → respuesta degradada ("No pude procesar, intente de nuevo")
3. Rate limit → cola con prioridad

### Control de Costos
- **Max iterations**: 10 por consulta (previene loops costosos)
- **Token budget**: Monitoreo per-request via LangSmith
- **Caching**: Checkpointer de LangGraph reutiliza contexto en sesiones
- **Modelo por tier**: Queries simples → GPT-3.5, complejas → GPT-4o
