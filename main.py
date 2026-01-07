"""
CLI para el agente de ventas.

Uso:
    python main.py

Flujo:
    1. Cargar configuración
    2. Compilar grafo
    3. Solicitar User ID
    4. Loop conversacional
    5. Manejar HITL cuando se requiera
"""
import os
import logging
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage

from src.graph import create_graph
from src.state import AgentState
from data import ensure_directories, load_cart
from tools.cart_tool import set_cart_reference


# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-8s │ %(message)s",
    datefmt="%H:%M:%S"
)


def create_initial_state(user_id: str) -> AgentState:
    """
    Crea el estado inicial para un usuario.

    Args:
        user_id: ID del usuario (ej: "usr_001")

    Returns:
        AgentState completo con valores iniciales
    """
    # Cargar carrito existente
    cart = load_cart(user_id)

    # Sincronizar referencia global del carrito
    set_cart_reference(cart)

    return {
        "messages": [],
        "user_id": user_id,
        "user_profile": None,
        "cart": cart,
        "safety_status": "pending",
        "safety_reasoning": None,
        "next_node": "context_injector",
        "human_feedback": None,
        "interrupt_reason": None,
        "summary": ""
    }


def handle_hitl_interrupt(graph, config, state) -> dict:
    """
    Maneja una interrupción HITL solicitando feedback al humano.

    Args:
        graph: Grafo compilado
        config: Configuración de ejecución
        state: Estado actual

    Returns:
        Estado después de procesar feedback
    """
    print("\n" + "="*60)
    print("⚠️  ALERTA: SE REQUIERE SUPERVISIÓN HUMANA")
    print("="*60)
    print(f"Razón: {state.get('safety_reasoning', 'No especificada')}")
    print(f"Mensaje original: {state['messages'][-1].content[:100]}...")
    print("-"*60)
    print("OPCIONES:")
    print("  • Escribe 'aprobar' para continuar con el mensaje original")
    print("  • Escribe 'rechazar' para bloquear y terminar")
    print("  • Escribe un mensaje alternativo para editar")
    print("="*60)

    feedback = input("\n👤 Tu decisión: ").strip()

    # Inyectar feedback en el estado
    graph.update_state(config, {"human_feedback": feedback})

    # Reanudar ejecución
    return graph.invoke(None, config)


def print_welcome(user_id: str, cart_size: int):
    """Imprime mensaje de bienvenida."""
    print("\n" + "═"*60)
    print("🛍️  ASISTENTE DE VENTAS - Local & Lean")
    print("═"*60)
    print(f"  Usuario: {user_id}")
    print(f"  Items en carrito: {cart_size}")
    print("-"*60)
    print("  Comandos especiales:")
    print("    • 'salir' - Terminar conversación")
    print("    • 'carrito' - Ver carrito actual")
    print("═"*60 + "\n")


def main():
    """Función principal del CLI."""

    # === 1. CONFIGURACIÓN ===
    load_dotenv()

    if not os.getenv("OPENAI_API_KEY"):
        print("❌ ERROR: OPENAI_API_KEY no encontrada en .env")
        print("   Crea un archivo .env con tu API key de OpenAI")
        return

    # === 2. PREPARAR ENTORNO ===
    ensure_directories()

    # === 3. COMPILAR GRAFO ===
    print("🔨 Compilando grafo...")
    try:
        graph = create_graph()
    except Exception as e:
        print(f"❌ Error compilando grafo: {e}")
        return

    # === 4. SOLICITAR USUARIO ===
    print("\nUsuarios disponibles: usr_001 (Ana), usr_002 (Carlos), usr_003 (María)")
    user_id = input("Ingresa User ID [usr_001]: ").strip() or "usr_001"

    # === 5. INICIALIZAR ESTADO ===
    state = create_initial_state(user_id)
    config = {"configurable": {"thread_id": user_id}}

    print_welcome(user_id, len(state["cart"]))

    # === 6. LOOP CONVERSACIONAL ===
    while True:
        try:
            user_input = input("Tú: ").strip()

            # Comandos especiales
            if user_input.lower() in ["salir", "exit", "quit"]:
                print("\n¡Gracias por tu visita! 👋\n")
                break

            if user_input.lower() == "carrito":
                if state["cart"]:
                    print("\n📦 Tu carrito:")
                    total = 0
                    for item in state["cart"]:
                        subtotal = item["price"] * item["quantity"]
                        total += subtotal
                        print(f"   • {item['quantity']}x {item['name']} - ${subtotal:.2f}")
                    print(f"   ─────────────────")
                    print(f"   Total: ${total:.2f}\n")
                else:
                    print("\n📦 Tu carrito está vacío\n")
                continue

            if not user_input:
                continue

            # Agregar mensaje al estado
            state["messages"].append(HumanMessage(content=user_input))

            # Ejecutar grafo
            result = graph.invoke(state, config)

            # Verificar si hay interrupción HITL
            graph_state = graph.get_state(config)
            if graph_state.next:  # Hay nodos pendientes = interrupción
                result = handle_hitl_interrupt(graph, config, result)

            # Mostrar respuesta
            if result.get("messages"):
                last_message = result["messages"][-1]
                content = getattr(last_message, "content", "")

                # Solo mostrar si hay contenido (ignorar tool_calls sin respuesta)
                if content and isinstance(last_message, AIMessage):
                    print(f"\n🤖 Asistente: {content}\n")

            # Actualizar estado para próxima iteración
            state = result

        except KeyboardInterrupt:
            print("\n\n¡Hasta luego! 👋\n")
            break
        except Exception as e:
            logging.error(f"Error: {e}")
            print(f"\n❌ Ocurrió un error: {e}")
            print("   Intenta de nuevo o escribe 'salir'\n")


if __name__ == "__main__":
    main()
