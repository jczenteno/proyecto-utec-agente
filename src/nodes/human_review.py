"""
Nodo HumanReview: Procesa intervención humana (HITL).

Este nodo se ejecuta DESPUÉS de que el grafo se pausó esperando
feedback humano. El feedback llega en state['human_feedback'].

Tipos de feedback esperados:
- "aprobar" / "approve" → Continuar al SalesAgent
- "rechazar" / "reject" → Terminar conversación
- [cualquier otro texto] → Usar como mensaje editado

El flujo HITL completo:
1. Guardrail clasifica como "risky"
2. Grafo se pausa (interrupt_before=["human_review"])
3. CLI muestra alerta y pide input al humano
4. Humano escribe feedback
5. CLI inyecta feedback con graph.update_state()
6. Grafo reanuda y ejecuta este nodo
"""
import logging
from langchain_core.messages import HumanMessage
from src.state import AgentState


# Palabras clave de aprobación (case-insensitive)
APPROVE_KEYWORDS = {"aprobar", "approve", "ok", "sí", "si", "yes", "continuar"}
REJECT_KEYWORDS = {"rechazar", "reject", "no", "bloquear", "block", "denegar"}


def process_human_review(state: AgentState) -> dict:
    """
    Procesa el feedback del supervisor humano.

    Args:
        state: Estado con 'human_feedback' inyectado

    Returns:
        dict con 'next_node' y posibles modificaciones al estado

    Comportamiento según feedback:
        - Aprobación → next_node="sales_agent", safety_status="safe"
        - Rechazo → next_node="end"
        - Edición → reemplaza mensaje, next_node="sales_agent"
    """
    feedback = state.get("human_feedback", "")

    # Sin feedback = terminar por seguridad
    if not feedback:
        logging.warning("⚠️ HumanReview sin feedback, terminando")
        return {"next_node": "end"}

    feedback_lower = feedback.lower().strip()

    # === CASO 1: Aprobación ===
    if feedback_lower in APPROVE_KEYWORDS:
        logging.info("✅ Supervisor APROBÓ el mensaje")
        return {
            "next_node": "sales_agent",
            "safety_status": "safe",
            "safety_reasoning": "Aprobado por supervisor humano",
            "human_feedback": None  # Limpiar para próxima iteración
        }

    # === CASO 2: Rechazo ===
    if feedback_lower in REJECT_KEYWORDS:
        logging.info("🚫 Supervisor RECHAZÓ el mensaje")
        return {
            "next_node": "end",
            "safety_reasoning": "Rechazado por supervisor humano",
            "human_feedback": None
        }

    # === CASO 3: Edición ===
    # El feedback es un mensaje alternativo/corregido
    logging.info(f"✏️ Supervisor EDITÓ el mensaje: '{feedback[:50]}...'")

    return {
        "messages": [HumanMessage(content=feedback)],
        "next_node": "sales_agent",
        "safety_status": "safe",
        "safety_reasoning": f"Mensaje editado por supervisor: {feedback[:50]}...",
        "human_feedback": None
    }
