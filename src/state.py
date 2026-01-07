"""
Definición del estado central del agente.

AgentState es el esquema que define TODA la información que fluye
entre los nodos del grafo. Cada nodo lee del estado y retorna
un diccionario parcial que LangGraph mergea automáticamente.

IMPORTANTE:
- El campo 'messages' usa add_messages para acumular, no sobrescribir
- Los valores de 'safety_status' están estrictamente definidos
- Todos los campos opcionales inician en None

Uso en nodos:
    def my_node(state: AgentState) -> dict:
        # Leer del estado
        user_id = state["user_id"]

        # Retornar solo lo que cambió
        return {"safety_status": "safe"}
"""
from typing import TypedDict, Annotated, List, Optional, Any
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage


# ============================================================
# TIPOS AUXILIARES
# ============================================================

class UserProfile(TypedDict):
    """
    Perfil de usuario extraído de MOCK_USERS.

    Attributes:
        name: Nombre completo del usuario
        preferences: Dict con style, budget, sizes
        purchase_history: Lista de compras anteriores
    """
    name: str
    preferences: dict
    purchase_history: List[dict]


class CartItem(TypedDict):
    """
    Item individual del carrito de compras.

    Attributes:
        product_id: ID del producto (referencia a MOCK_CATALOG)
        name: Nombre del producto (denormalizado para display)
        quantity: Cantidad solicitada
        price: Precio unitario al momento de agregar
    """
    product_id: int
    name: str
    quantity: int
    price: float


# ============================================================
# ESTADO PRINCIPAL
# ============================================================

class AgentState(TypedDict):
    """
    Estado completo del agente de ventas.

    Organización por responsabilidad:

    NÚCLEO DE CONVERSACIÓN
    ----------------------
    - messages: Historial completo (acumulativo via add_messages)

    CONTEXTO DE NEGOCIO
    -------------------
    - user_id: Identificador del usuario actual
    - user_profile: String formateado con info del usuario para el LLM
    - cart: Lista de items en el carrito

    SEGURIDAD Y GUARDRAILS
    ----------------------
    - safety_status: Estado de seguridad del último mensaje
      Valores: "pending" | "safe" | "risky" | "violation"
    - safety_reasoning: Explicación del veredicto del guardrail

    CONTROL DE FLUJO Y HITL
    -----------------------
    - next_node: Siguiente nodo a ejecutar (usado por routers)
      Valores: "guardrail" | "sales_agent" | "human_review" | "end"
    - human_feedback: Feedback del supervisor humano (cuando aplica)
    - interrupt_reason: Razón de la pausa HITL

    MEMORIA Y OPTIMIZACIÓN
    ----------------------
    - summary: Resumen de conversación antigua (cuando se comprime)
    """

    # ===== NÚCLEO DE CONVERSACIÓN =====
    # add_messages hace que los nuevos mensajes se AGREGUEN, no sobrescriban
    messages: Annotated[List[AnyMessage], add_messages]

    # ===== CONTEXTO DE NEGOCIO =====
    user_id: str
    user_profile: Optional[str]  # String formateado, no dict
    cart: List[CartItem]

    # ===== SEGURIDAD Y GUARDRAILS =====
    safety_status: str           # "pending" | "safe" | "risky" | "violation"
    safety_reasoning: Optional[str]

    # ===== CONTROL DE FLUJO Y HITL =====
    next_node: str               # "guardrail" | "sales_agent" | "human_review" | "end"
    human_feedback: Optional[str]
    interrupt_reason: Optional[str]

    # ===== MEMORIA Y OPTIMIZACIÓN =====
    summary: str
