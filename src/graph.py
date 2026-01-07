"""
Construcción y compilación del grafo LangGraph.

Este módulo:
1. Define funciones router para edges condicionales
2. Crea el StateGraph con todos los nodos
3. Conecta nodos con edges (lineales y condicionales)
4. Configura checkpointer para HITL
5. Compila el grafo ejecutable

Uso:
    from src.graph import create_graph
    graph = create_graph()
    result = graph.invoke(initial_state, config)
"""
import logging
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver

from src.state import AgentState
from src.nodes.context_injector import inject_context
from src.nodes.guardrail import run_guardrail
from src.nodes.sales_agent import run_sales_agent
from src.nodes.human_review import process_human_review
from src.nodes.memory_optimizer import optimize_memory


# ============================================================
# FUNCIONES ROUTER
# ============================================================

def route_after_guardrail(state: AgentState) -> str:
    """
    Router que decide el siguiente nodo según safety_status.

    Mapeo:
        "safe" → "sales_agent" (procesar normalmente)
        "risky" → "human_review" (requiere supervisión)
        "violation" → END (bloquear)

    Args:
        state: Estado con 'safety_status'

    Returns:
        Nombre del siguiente nodo
    """
    status = state.get("safety_status", "risky")

    if status == "violation":
        logging.warning(f"🚫 Router: VIOLATION → END")
        return "end"
    elif status == "risky":
        logging.info(f"⚠️ Router: RISKY → human_review")
        return "human_review"
    else:
        logging.info(f"✅ Router: SAFE → sales_agent")
        return "sales_agent"


def route_after_human_review(state: AgentState) -> str:
    """
    Router que decide el siguiente nodo después de HITL.

    Lee 'next_node' que fue seteado por process_human_review().

    Args:
        state: Estado con 'next_node'

    Returns:
        "sales_agent" o "end"
    """
    next_node = state.get("next_node", "end")
    logging.info(f"👤 Router post-HITL: {next_node}")
    return next_node


# ============================================================
# CONSTRUCCIÓN DEL GRAFO
# ============================================================

def create_graph(checkpoint_path: str = "data/checkpoints/state.sqlite"):
    """
    Construye y compila el grafo de ejecución.

    Args:
        checkpoint_path: Ruta al archivo SQLite para persistencia HITL

    Returns:
        Grafo compilado (CompiledStateGraph)

    Estructura del grafo:
        START → context_injector → guardrail → [router]
                                                   │
                                    ┌──────────────┼──────────────┐
                                    ↓              ↓              ↓
                              sales_agent    human_review        END
                                    │              │
                                    ↓              ↓
                             memory_optimizer → END
                                                [router] → sales_agent
    """
    # 1. Crear grafo con tipo de estado
    workflow = StateGraph(AgentState)

    # 2. Agregar nodos
    workflow.add_node("context_injector", inject_context)
    workflow.add_node("guardrail", run_guardrail)
    workflow.add_node("sales_agent", run_sales_agent)
    workflow.add_node("human_review", process_human_review)
    workflow.add_node("memory_optimizer", optimize_memory)

    # 3. Definir punto de entrada
    workflow.set_entry_point("context_injector")

    # 4. Conectar nodos

    # Edge lineal: context_injector → guardrail
    workflow.add_edge("context_injector", "guardrail")

    # Edge condicional: guardrail → [sales_agent | human_review | END]
    workflow.add_conditional_edges(
        "guardrail",
        route_after_guardrail,
        {
            "sales_agent": "sales_agent",
            "human_review": "human_review",
            "end": END
        }
    )

    # Edge condicional: human_review → [sales_agent | END]
    workflow.add_conditional_edges(
        "human_review",
        route_after_human_review,
        {
            "sales_agent": "sales_agent",
            "end": END
        }
    )

    # Edges lineales finales
    workflow.add_edge("sales_agent", "memory_optimizer")
    workflow.add_edge("memory_optimizer", END)

    # 5. Configurar checkpointer para HITL
    checkpointer = SqliteSaver.from_conn_string(checkpoint_path)

    # 6. Compilar con interrupción antes de human_review
    # Esto permite que el grafo se pause esperando input humano
    compiled = workflow.compile(
        checkpointer=checkpointer,
        interrupt_before=["human_review"]
    )

    logging.info("✅ Grafo compilado exitosamente")
    return compiled
