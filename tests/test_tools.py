"""Tests para las herramientas del agente."""
import pytest
from tools.search_tool import search_products
from tools.stock_tool import check_stock
from tools.cart_tool import add_to_cart, set_cart_reference


class TestSearchProducts:
    """Tests para la herramienta de búsqueda."""

    def test_finds_by_name(self):
        """Debe encontrar productos por nombre."""
        results = search_products.invoke({"query": "zapatillas"})

        assert len(results) > 0
        assert any(p["id"] == 101 for p in results)

    def test_finds_by_tag(self):
        """Debe encontrar productos por tag."""
        results = search_products.invoke({"query": "deportivo"})

        assert len(results) > 0

    def test_returns_empty_for_no_match(self):
        """Debe retornar lista vacía si no hay coincidencias."""
        results = search_products.invoke({"query": "xyznonexistent123"})

        assert len(results) == 0

    def test_respects_max_price_filter(self):
        """Debe respetar filtro de precio máximo."""
        results = search_products.invoke({
            "query": "zapatillas",
            "filters": {"max_price": 80.0}
        })

        for product in results:
            assert product["price"] <= 80.0


class TestCheckStock:
    """Tests para la herramienta de verificación de stock."""

    def test_product_with_stock(self):
        """Producto con stock debe indicar disponible."""
        result = check_stock.invoke({"product_id": 101})

        assert result["available"] is True
        assert result["stock"] > 0

    def test_product_without_stock(self):
        """Producto sin stock debe indicar no disponible."""
        result = check_stock.invoke({"product_id": 102})

        assert result["available"] is False
        assert result["stock"] == 0

    def test_nonexistent_product(self):
        """Producto inexistente debe indicar error."""
        result = check_stock.invoke({"product_id": 9999})

        assert result["available"] is False
        assert "error" in result


class TestAddToCart:
    """Tests para la herramienta de carrito."""

    def setup_method(self):
        """Reset carrito antes de cada test."""
        set_cart_reference([])

    def test_add_valid_product(self):
        """Debe agregar producto válido al carrito."""
        result = add_to_cart.invoke({"product_id": 101, "quantity": 1})

        assert result["success"] is True
        assert result["cart_total"] == 1

    def test_add_product_no_stock(self):
        """Debe fallar si no hay stock suficiente."""
        result = add_to_cart.invoke({"product_id": 102, "quantity": 1})

        assert result["success"] is False
        assert "insuficiente" in result["message"].lower()

    def test_add_nonexistent_product(self):
        """Debe fallar si producto no existe."""
        result = add_to_cart.invoke({"product_id": 9999, "quantity": 1})

        assert result["success"] is False
        assert "no encontrado" in result["message"].lower()
