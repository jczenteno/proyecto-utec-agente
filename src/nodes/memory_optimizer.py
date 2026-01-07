"""
Nodo MemoryOptimizer: Gestión de memoria y persistencia.

Este nodo tiene dos responsabilidades:

1. COMPRESIÓN DE HISTORIAL
   - Si hay más de 10 mensajes, comprime los antiguos
   - Usa LLM para generar resumen de 1 párrafo
   - Mantiene últimos 5 mensajes intactos
   - Reemplaza historial con: [SystemMessage(resumen), ...últimos 5]

2. PERSISTENCIA DE CARRITO
   - Guarda carrito actual a user_sessions.json
   - Permite recuperar carrito si la sesión se reinicia

¿Por qué 10 mensajes?
- Contexto típico de GPT-4: ~8K tokens
- 10 mensajes ≈ 2-3K tokens (espacio seguro)
- Últimos 5 mensajes ≈ 1K tokens (contexto reciente)
- Resumen ≈ 200 tokens
"""
import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from src.state import AgentState
from data import save_cart


# Umbral para activar compresión
MESSAGE_THRESHOLD = 10
KEEP_RECENT = 5


def optimize_memory(state: AgentState) -> dict:
    """
    Optimiza memoria comprimiendo historial y persistiendo carrito.

    Args:
        state: Estado completo

    Returns:
        dict con 'messages' comprimidos y 'summary' (si aplica)
    """
    messages = state.get("messages", [])
    user_id = state.get("user_id", "")
    cart = state.get("cart", [])

    # === PERSISTENCIA DE CARRITO ===
    if cart:
        save_cart(user_id, cart)

    # === COMPRESIÓN DE HISTORIAL ===
    if len(messages) <= MESSAGE_THRESHOLD:
        logging.info(f"📊 Historial OK: {len(messages)} mensajes (umbral: {MESSAGE_THRESHOLD})")
        return {}

    logging.info(f"🗜️ Comprimiendo historial: {len(messages)} → ~{KEEP_RECENT + 1} mensajes")

    # Separar mensajes antiguos y recientes
    old_messages = messages[:-KEEP_RECENT]
    recent_messages = messages[-KEEP_RECENT:]

    # Preparar texto para resumir
    text_parts = []
    for msg in old_messages:
        msg_type = getattr(msg, "type", "unknown")
        content = getattr(msg, "content", str(msg))
        if content:  # Ignorar mensajes vacíos (tool_calls)
            text_parts.append(f"{msg_type}: {content}")

    text_to_summarize = "\n".join(text_parts)

    # Generar resumen con LLM
    try:
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)

        summary_prompt = f"""Resume esta conversación de ventas en UN SOLO PÁRRAFO conciso.
Incluye: productos mencionados, preferencias expresadas, decisiones tomadas.
NO incluyas: saludos, despedidas, información redundante.

Conversación:
{text_to_summarize}"""

        response = llm.invoke([HumanMessage(content=summary_prompt)])
        summary = response.content

        logging.info(f"✅ Resumen generado: {len(summary)} caracteres")

    except Exception as e:
        logging.error(f"❌ Error generando resumen: {e}")
        summary = "Resumen no disponible por error de procesamiento."

    # Reconstruir historial comprimido
    new_messages = [
        SystemMessage(content=f"[RESUMEN DE CONVERSACIÓN ANTERIOR]\n{summary}"),
        *recent_messages
    ]

    return {
        "messages": new_messages,
        "summary": summary
    }
