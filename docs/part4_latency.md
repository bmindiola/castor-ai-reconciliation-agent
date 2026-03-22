# Parte 4: Gestión de Incidentes - Latencia Alta

## Escenario
Las consultas al agente comienzan a responder con latencia > 10s (P95), degradando la experiencia del usuario. El SLA objetivo es P95 < 5s.

## Detección

### Métricas Clave
| Métrica | Normal | Alerta | Crítico |
|---------|--------|--------|---------|
| P50 latencia | < 2s | > 3s | > 5s |
| P95 latencia | < 5s | > 8s | > 15s |
| P99 latencia | < 8s | > 12s | > 20s |
| Timeout rate | < 1% | > 3% | > 10% |
| Agent iterations/query | ~2-3 | > 5 | > 8 |

### Fuentes de Latencia
```
Request total: ~3-5s
├── Middleware validation: ~5ms
├── LLM Reason (1st): ~800ms
├── Tool: get_erp_data: ~50ms (mock) / ~200ms (real DB)
├── LLM Reason (2nd): ~800ms
├── Tool: calculate_tax: ~10ms
├── LLM Reason (3rd): ~800ms
├── Guardrail: ~5ms
└── Response serialization: ~2ms
```

## Respuesta al Incidente

### Nivel 1: Triage (0-10 min)
1. **Identificar el cuello de botella**:
   - ¿Es el LLM? → Verificar status page de OpenAI/Azure
   - ¿Son las herramientas? → Revisar latencia del ERP
   - ¿Es el agente? → Verificar iteration_count promedio
2. **Verificar infraestructura**: Container App CPU/memory, scaling events

### Nivel 2: Mitigación (10-30 min)

#### Si el LLM es lento:
- Reducir `max_tokens` en la respuesta
- Cambiar a modelo más rápido: `gpt-4o-mini` (temporal)
- Activar streaming SSE para dar feedback inmediato al usuario

#### Si el agente hace demasiadas iteraciones:
- Reducir `max_agent_iterations` de 10 a 5
- Mejorar system prompt para ser más directivo
- Precalentar el contexto con few-shot más específicos

#### Si la infra está saturada:
- Scale out: aumentar `max_replicas` en Container App
- Verificar throttling en Azure OpenAI (TPM limits)
- Revisar connection pooling al ERP

### Nivel 3: Optimización (30min-4h)

1. **Paralelizar tool calls**: Si el agente necesita múltiples herramientas, ejecutarlas en paralelo
2. **Caching de respuestas**: Cache semántico para queries similares
3. **Prompt optimization**: Reducir tokens del system prompt sin perder calidad
4. **Model routing**: Queries simples → gpt-4o-mini, complejas → gpt-4o

## Streaming como Mitigación de UX

Incluso con latencia alta, el streaming SSE mejora la experiencia percibida:

```
Evento 1 (0ms):   {"event": "status", "data": "Consultando ERP..."}
Evento 2 (200ms): {"event": "status", "data": "Ejecutando: get_erp_data"}
Evento 3 (300ms): {"event": "status", "data": "Herramienta completada"}
Evento 4 (800ms): {"event": "token", "data": "El"}
Evento 5 (820ms): {"event": "token", "data": " envío"}
...
Evento N:         {"event": "done", "data": ""}
```

El usuario ve progreso continuo, reduciendo la latencia percibida de 5s a < 200ms.

## Prevención

### Presupuesto de Latencia
- Cada nodo del grafo tiene un budget: Reason ≤ 1s, Tool ≤ 500ms
- Si un nodo excede su budget → log warning + métricas

### Autoscaling
```hcl
# Container App scaling rule
min_replicas = 1
max_replicas = 5
# Scale on concurrent HTTP requests
```

### Circuit Breaker
Si el LLM tiene latencia > 15s por 3 requests consecutivos:
1. Activar respuesta degradada
2. Retornar datos del ERP sin análisis LLM
3. Alertar al equipo para investigación
