# Parte 4: Gestión de Incidentes - Drift del Modelo

## Escenario
El modelo comienza a generar respuestas inconsistentes con los datos del ERP. Por ejemplo, reporta discrepancias donde no las hay, o calcula tasas de impuestos incorrectas.

## Detección

### Señales Tempranas
1. **Caída en métricas de Ragas**: faithfulness < 0.8 en evaluación periódica
2. **Aumento en guardrail triggers**: El nodo guardrail sanitiza más respuestas de lo normal
3. **Discrepancia datos-respuesta**: Log analysis muestra divergencia entre tool results y respuesta final
4. **Feedback de usuarios**: Reportes de respuestas incorrectas

### Monitoreo Automatizado
```python
# Evaluación periódica contra golden dataset
# Cron: cada 6 horas
async def scheduled_evaluation():
    results = await run_ragas_evaluation(golden_dataset)
    if results["faithfulness"] < 0.8:
        alert("MODEL_DRIFT_DETECTED", severity="high", metrics=results)
```

## Respuesta al Incidente

### Nivel 1: Respuesta Inmediata (0-15 min)
1. **Confirmar el drift**: Ejecutar golden dataset manualmente, verificar scores
2. **Revisar cambios recientes**: ¿Se actualizó el modelo? ¿Cambió un prompt? ¿Se modificaron herramientas?
3. **Comunicar**: Notificar al equipo via Slack/PagerDuty

### Nivel 2: Mitigación (15-60 min)
1. **Rollback de prompt**: Si el drift coincide con un cambio de prompt, revertir
2. **Pin de versión**: Fijar la versión del modelo (e.g., `gpt-4o-2024-08-06`)
3. **Aumentar guardrails**: Temporalmente endurecer validación de output
4. **Fallback manual**: Si el drift es severo, activar modo "retrieval-only" (RAG sin agente)

### Nivel 3: Resolución (1-24h)
1. **Root cause analysis**:
   - ¿El proveedor del LLM hizo un update? (changelog de OpenAI)
   - ¿Cambiaron los datos del ERP mock?
   - ¿El prompt system fue modificado?
2. **Actualizar golden dataset**: Agregar los casos que fallaron como nuevos test cases
3. **Ajustar prompts**: Fine-tune del system prompt con few-shot examples correctivos
4. **Validar fix**: Re-ejecutar evaluación completa, confirmar scores ≥ 0.8

## Prevención

### Versionado de Prompts
- Todos los prompts viven en `agent/prompts.py`, versionados con Git
- Cada cambio de prompt dispara evaluación completa en CI

### Pin de Modelo
```python
# settings.py - Siempre usar versión específica
llm_model: str = Field(default="gpt-4o-2024-08-06")
```

### Evaluación Continua
- Golden dataset ejecutado en cada PR
- Evaluación programada cada 6h en producción
- Dashboard con tendencias de scores

### Guardrails como Safety Net
El nodo `guardrail` en el grafo actúa como última línea de defensa:
- Valida que los números en la respuesta coincidan con datos de herramientas
- Scrubea PII antes de enviar al usuario
- Bloquea respuestas con patrones prohibidos
