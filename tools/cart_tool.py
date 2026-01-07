"""
Tool de gestión de carrito.

Permite agregar productos al carrito del usuario.
Valida existencia del producto y disponibilidad de stock.

NOTA: Esta tool modifica estado global (_current_cart).
El estado debe sincronizarse al inicio de cada sesión.
"""
from langchain_core.tools import tool
from data.mock_db import get_product_by_id

# Variable global para el carrito actual
# Se sincroniza con state["cart"] via set_cart_reference()
_current_cart = []


def set_cart_reference(cart_list: list) -> None:
    """
    Establece la referencia al carrito del estado.

    Llamar al inicio de cada sesión para sincronizar.

    Args:
        cart_list: Lista de CartItem del estado
    """
    global _current_cart
    _current_cart = cart_list


def get_cart_reference() -> list:
    """Obtiene la referencia actual del carrito."""
    return _current_cart


@tool
def add_to_cart(product_id: int, quantity: int = 1) -> dict:
    """
    Agrega un producto al carrito de compras.

    IMPORTANTE: Solo usar cuando el cliente confirme explícitamente.
    Frases de confirmación: "sí", "agrégalo", "lo quiero", "perfecto"

    Args:
        product_id: ID del producto a agregar
        quantity: Cantidad a agregar (default: 1)

    Returns:
        {
            "success": bool,
            "message": str (descripción del resultado),
            "cart_total": int (items totales en carrito)
        }

    Ejemplos:
        add_to_cart(101) → {"success": True, "message": "Agregado 1x Zapatillas Running Pro", "cart_total": 1}
        add_to_cart(102) → {"success": False, "message": "Stock insuficiente. Disponible: 0", "cart_total": 0}
        add_to_cart(999) → {"success": False, "message": "Producto no encontrado", "cart_total": 0}
    """
    global _current_cart

    # Validar producto existe
    product = get_product_by_id(product_id)
    if not product:
        return {
            "success": False,
            "message": "Producto no encontrado",
            "cart_total": len(_current_cart)
        }

    # Validar stock disponible
    if product["stock_qty"] < quantity:
        return {
            "success": False,
            "message": f"Stock insuficiente. Disponible: {product['stock_qty']}",
            "cart_total": len(_current_cart)
        }

    # Crear item del carrito
    cart_item = {
        "product_id": product_id,
        "name": product["name"],
        "quantity": quantity,
        "price": product["price"]
    }

    # Agregar al carrito
    _current_cart.append(cart_item)

    return {
        "success": True,
        "message": f"Agregado {quantity}x {product['name']} al carrito",
        "cart_total": len(_current_cart)
    }
