"""
Nodo SalesAgent: Agente principal de ventas.

Este es el "cerebro" del sistema. Un LLM con acceso a herramientas
que puede buscar productos, verificar stock y agregar al carrito.

Características:
- System prompt personalizado con contexto del usuario
- Acceso a 3 tools: search_products, check_stock, add_to_cart
- bind_tools() permite que el LLM decida cuándo usar cada tool
- LangGraph ejecuta los tool_calls automáticamente

Flujo interno:
    1. Construir system prompt con user_profile
    2. Preparar mensajes (system + historial)
    3. Invocar LLM con tools
    4. Retornar respuesta (puede incluir tool_calls)
"""
import os
import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, AIMessage
from src.state import AgentState
from tools.search_tool import search_products
from tools.stock_tool import check_stock
from tools.cart_tool import add_to_cart


def run_sales_agent(state: AgentState) -> dict:
    """
    Ejecuta el agente de ventas con herramientas.

    Args:
        state: Estado con 'messages' y 'user_profile'

    Returns:
        dict con 'messages' conteniendo respuesta del agente
    """
    # Configurar herramientas disponibles
    tools = [search_products, check_stock, add_to_cart]

    # Configurar LLM con tools
    llm = ChatOpenAI(
        model=os.getenv("MODEL_NAME", "gpt-4o-mini"),
        temperature=float(os.getenv("TEMPERATURE", "0.3"))
    )
    agent_llm = llm.bind_tools(tools)

    # Obtener contexto del usuario
    user_profile = state.get("user_profile", "Sin información de perfil")

    # System prompt con personalización
    system_prompt = f"""Eres un asistente de ventas experto, amigable y profesional para una tienda de ropa y calzado.

══════════════════════════════════════════════════════
CONTEXTO DEL CLIENTE ACTUAL
══════════════════════════════════════════════════════
{user_profile}

══════════════════════════════════════════════════════
TUS INSTRUCCIONES
══════════════════════════════════════════════════════

1. BÚSQUEDA DE PRODUCTOS
   - Usa search_products(query) para buscar según lo que pida el cliente
   - Puedes agregar filters={{"category": "...", "max_price": ...}}
   - Siempre presenta los resultados de forma amigable

2. VERIFICACIÓN DE STOCK
   - ANTES de recomendar un producto, verifica stock con check_stock(product_id)
   - Si no hay stock, sugiere alternativas similares
   - Nunca prometas algo que no está disponible

3. CARRITO DE COMPRAS
   - Solo usa add_to_cart(product_id, quantity) cuando el cliente CONFIRME
   - Frases de confirmación: "sí", "agrégalo", "lo quiero", "perfecto"
   - Si hay ambigüedad, pregunta primero

4. RESTRICCIONES IMPORTANTES
   - NO inventes precios ni características
   - NO agregues productos sin confirmación explícita
   - NO accedas a datos que no estén en las herramientas

5. TONO Y ESTILO
   - Sé conversacional y cálido
   - Usa emojis con moderación (1-2 por mensaje)
   - Personaliza según el perfil del cliente
   - Si no entiendes algo, pregunta"""

    # Preparar mensajes para el LLM
    messages_for_llm = [
        SystemMessage(content=system_prompt),
        *state["messages"]  # Historial completo
    ]

    try:
        # Invocar LLM
        response = agent_llm.invoke(messages_for_llm)

        # Log para debugging
        content_preview = response.content[:100] if response.content else "[tool_call]"
        logging.info(f"🤖 SalesAgent: {content_preview}...")

        return {"messages": [response]}

    except Exception as e:
        logging.error(f"❌ Error en SalesAgent: {e}")
        error_message = AIMessage(
            content="Lo siento, tuve un problema procesando tu solicitud. ¿Podrías repetirla?"
        )
        return {"messages": [error_message]}
