"""
Tool de verificación de stock.

Consulta la disponibilidad de un producto específico por ID.
Importante: El agente debe usar esto ANTES de recomendar productos.
"""
from langchain_core.tools import tool
from data.mock_db import get_product_by_id


@tool
def check_stock(product_id: int) -> dict:
    """
    Verifica la disponibilidad de stock para un producto.

    Args:
        product_id: ID numérico del producto (ej: 101, 102, 103)

    Returns:
        Diccionario con información de stock:
        {
            "product_id": int,
            "name": str (si existe),
            "stock": int (cantidad disponible),
            "available": bool (True si stock > 0),
            "error": str (solo si producto no existe)
        }

    Ejemplos:
        check_stock(101) → {"product_id": 101, "name": "Zapatillas Running Pro", "stock": 15, "available": True}
        check_stock(102) → {"product_id": 102, "name": "Camiseta Dry-Fit", "stock": 0, "available": False}
        check_stock(999) → {"product_id": 999, "stock": 0, "available": False, "error": "Producto no encontrado"}
    """
    product = get_product_by_id(product_id)

    if not product:
        return {
            "product_id": product_id,
            "stock": 0,
            "available": False,
            "error": "Producto no encontrado"
        }

    return {
        "product_id": product_id,
        "name": product["name"],
        "stock": product["stock_qty"],
        "available": product["stock_qty"] > 0
    }
