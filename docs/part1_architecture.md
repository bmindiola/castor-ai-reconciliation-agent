# Parte 1: Arquitectura del Sistema Multi-Agente

## Diseño del Sistema

### Patrón Arquitectónico: Hexagonal (Ports & Adapters)

El sistema sigue una arquitectura hexagonal donde el dominio de negocio (cálculos fiscales, reconciliación) está
completamente desacoplado de las implementaciones concretas (LLM, base de datos, vector store).

**Beneficios clave:**

- **Model-agnostic**: Cambiar de OpenAI a Azure OpenAI o Claude requiere solo un nuevo adapter
- **Testeable**: El dominio se prueba con tests unitarios puros, sin mocks de LLM
- **Extensible**: Agregar un nuevo proveedor ERP = implementar `ERPPort`

### Orquestación Multi-Agente con LangGraph

Se utiliza LangGraph `StateGraph` para implementar el patrón ReAct (Reasoning + Acting):

1. **Reason Node**: El LLM analiza la consulta y decide qué herramienta usar
2. **Tool Executor**: Ejecuta la herramienta seleccionada (ERP query, cálculo fiscal)
3. **Decision Node**: Evalúa si necesita más información o puede responder
4. **Guardrail Node**: Valida el output final (PII, patrones prohibidos)

El ciclo se repite hasta que el agente tiene suficiente información o alcanza el límite de iteraciones (10).

### Estado Tipado

```python
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    discrepancies: list[str]
    iteration_count: int
    should_continue: bool
    guardrail_passed: bool
```

El estado fluye a través del grafo, acumulando mensajes y resultados de herramientas. El `iteration_count` previene
loops infinitos.

### Tool Chaining

El agente encadena herramientas de forma autónoma:

1. `get_erp_data("4402")` → obtiene datos del pedido
2. Analiza los datos y decide verificar impuestos
3. `calculate_tax_discrepancy("4402")` → calcula y compara
4. Genera respuesta estructurada con los hallazgos

### RAG Pipeline

Para consultas sobre documentación (manuales de procedimiento):

- **Indexación**: PDF → chunks (1000 chars, 200 overlap) → ChromaDB con metadata
- **Retrieval**: Similarity search con filtros de metadata (tipo doc, página)
- **Generation**: LLM genera respuesta citando fuentes

## Diagrams

Ver [ARCHITECTURE DIAGRAM](./diagrams/System%20Architecture.png)
