"""
Tool de búsqueda de productos.

Implementa búsqueda por texto simple (case-insensitive) sobre:
- Nombre del producto
- Tags asociados

Soporta filtros opcionales por categoría y precio máximo.
"""
from typing import List, Dict, Optional
from langchain_core.tools import tool
from data.mock_db import MOCK_CATALOG


@tool
def search_products(query: str, filters: Optional[Dict] = None) -> List[Dict]:
    """
    Busca productos en el catálogo de ropa y calzado.

    Args:
        query: Término de búsqueda. Ejemplos:
               - "zapatillas" → busca en nombre y tags
               - "deportivo mujer" → busca productos con esos tags
               - "formal" → busca ropa formal
        filters: Filtros opcionales (dict):
               - category: "ropa" | "calzado"
               - max_price: precio máximo (float)

    Returns:
        Lista de hasta 5 productos con formato:
        [{"id": int, "name": str, "price": float, "stock": int}, ...]

    Ejemplos de uso:
        search_products("zapatillas")
        search_products("vestido", {"category": "ropa"})
        search_products("casual", {"max_price": 60.0})
    """
    query_lower = query.lower()
    results = []

    for product in MOCK_CATALOG:
        # Buscar en nombre
        if query_lower in product["name"].lower():
            results.append(product)
            continue

        # Buscar en tags
        if any(query_lower in tag.lower() for tag in product["tags"]):
            results.append(product)

    # Aplicar filtros opcionales
    if filters:
        if "category" in filters:
            results = [p for p in results if p["category"] == filters["category"]]

        if "max_price" in filters:
            results = [p for p in results if p["price"] <= filters["max_price"]]

    # Formatear y limitar resultados
    return [
        {
            "id": p["id"],
            "name": p["name"],
            "price": p["price"],
            "stock": p["stock_qty"]
        }
        for p in results[:5]
    ]
