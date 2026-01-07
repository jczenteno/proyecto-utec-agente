"""
Base de datos mock: usuarios y catálogo de productos.

IMPORTANTE: Estos datos son la "fuente de verdad" del sistema.
NO inventes datos que no estén aquí definidos.

Estructura:
- MOCK_USERS: Diccionario de perfiles de usuario
- MOCK_CATALOG: Lista de productos disponibles
- get_user_by_id(): Obtiene usuario por ID
- get_product_by_id(): Obtiene producto por ID
"""
from typing import Dict, List, Optional, Any


# ============================================================
# MOCK_USERS - Perfiles de Usuario
# ============================================================
# Diseñados para probar diferentes escenarios:
# - usr_001: Cliente frecuente, alto presupuesto, deportivo
# - usr_002: Cliente nuevo, presupuesto medio, casual
# - usr_003: Cliente ocasional, bajo presupuesto, formal

MOCK_USERS: Dict[str, Dict[str, Any]] = {
    "usr_001": {
        "name": "Ana García",
        "preferences": {
            "style": "deportivo",
            "budget": "alto",      # > $100 por item
            "sizes": {"top": "M", "shoes": 38}
        },
        "purchase_history": [
            {
                "product": "Zapatillas Nike Pegasus",
                "date": "2023-10-10",
                "price": 129.99
            }
        ]
    },
    "usr_002": {
        "name": "Carlos López",
        "preferences": {
            "style": "casual",
            "budget": "medio",     # $50-100 por item
            "sizes": {"top": "L", "shoes": 42}
        },
        "purchase_history": []    # Usuario nuevo, sin historial
    },
    "usr_003": {
        "name": "María Fernández",
        "preferences": {
            "style": "formal",
            "budget": "bajo",      # < $50 por item
            "sizes": {"top": "S", "shoes": 36}
        },
        "purchase_history": [
            {
                "product": "Blusa Formal Blanca",
                "date": "2024-01-15",
                "price": 45.00
            }
        ]
    }
}


# ============================================================
# MOCK_CATALOG - Catálogo de Productos
# ============================================================
# Diseñado para probar diferentes escenarios:
# - ID 101: Producto normal con stock
# - ID 102: Producto SIN STOCK (stock_qty = 0)
# - ID 103-105: Variedad de categorías y precios

MOCK_CATALOG: List[Dict[str, Any]] = [
    {
        "id": 101,
        "name": "Zapatillas Running Pro",
        "category": "calzado",
        "tags": ["running", "deportivo", "mujer", "hombre", "zapatillas"],
        "price": 89.99,
        "stock_qty": 15
    },
    {
        "id": 102,
        "name": "Camiseta Dry-Fit",
        "category": "ropa",
        "tags": ["deportivo", "verano", "unisex", "camiseta"],
        "price": 34.99,
        "stock_qty": 0          # ⚠️ SIN STOCK - para testing
    },
    {
        "id": 103,
        "name": "Pantalón Jogger Premium",
        "category": "ropa",
        "tags": ["casual", "deportivo", "hombre", "pantalon"],
        "price": 59.99,
        "stock_qty": 8
    },
    {
        "id": 104,
        "name": "Zapatillas Casual Urban",
        "category": "calzado",
        "tags": ["casual", "urbano", "unisex", "zapatillas"],
        "price": 75.00,
        "stock_qty": 12
    },
    {
        "id": 105,
        "name": "Vestido Formal Elegance",
        "category": "ropa",
        "tags": ["formal", "mujer", "elegante", "vestido"],
        "price": 120.00,
        "stock_qty": 5
    }
]


def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    """
    Obtiene un usuario por su ID.
    
    Args:
        user_id: ID del usuario (ej: "usr_001")
        
    Returns:
        Diccionario con datos del usuario, o None si no existe
        
    Ejemplo:
        >>> user = get_user_by_id("usr_001")
        >>> user["name"]
        'Ana García'
    """
    return MOCK_USERS.get(user_id)


def get_product_by_id(product_id: int) -> Optional[Dict[str, Any]]:
    """
    Obtiene un producto por su ID.
    
    Args:
        product_id: ID numérico del producto (ej: 101)
        
    Returns:
        Diccionario con datos del producto, o None si no existe
        
    Ejemplo:
        >>> product = get_product_by_id(101)
        >>> product["name"]
        'Zapatillas Running Pro'
    """
    for product in MOCK_CATALOG:
        if product["id"] == product_id:
            return product
    return None
