"""
Nodo ContextInjector: Inyecta contexto del usuario al inicio.

Este nodo es el PRIMERO en ejecutarse y su trabajo es:
1. Leer el user_id del estado
2. Buscar el perfil en MOCK_USERS
3. Formatear la información como string legible para el LLM
4. Retornar el perfil formateado

El string de perfil se usará en el system prompt del SalesAgent
para personalizar las recomendaciones.
"""
import logging
from src.state import AgentState
from data.mock_db import get_user_by_id


def inject_context(state: AgentState) -> dict:
    """
    Carga el perfil del usuario y construye contexto para el LLM.

    Args:
        state: Estado actual con 'user_id' requerido

    Returns:
        dict con 'user_profile' (str formateado)

    Comportamiento:
        - Usuario existe → perfil completo con preferencias e historial
        - Usuario no existe → perfil genérico "Usuario nuevo"
    """
    user_id = state.get("user_id", "unknown")
    user = get_user_by_id(user_id)

    if not user:
        logging.info(f"👤 Usuario {user_id} no encontrado → perfil genérico")
        return {"user_profile": "Usuario nuevo sin historial previo."}

    # Extraer datos del perfil
    prefs = user["preferences"]
    history = user["purchase_history"]

    # Construir string contextual estructurado
    profile_parts = [
        f"Usuario: {user['name']}.",
        f"Estilo preferido: {prefs['style'].capitalize()}.",
        f"Presupuesto: {prefs['budget'].capitalize()}.",
        f"Tallas: Top {prefs['sizes']['top']}, Zapatos {prefs['sizes']['shoes']}."
    ]

    # Agregar historial si existe
    if history:
        history_items = [f"{h['product']} ({h['date']})" for h in history]
        profile_parts.append(f"Compras anteriores: {', '.join(history_items)}.")
    else:
        profile_parts.append("Sin compras anteriores.")

    profile = " ".join(profile_parts)

    logging.info(f"👤 Contexto inyectado para {user_id}: {user['name']}")
    return {"user_profile": profile}
