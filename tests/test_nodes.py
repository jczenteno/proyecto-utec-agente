"""Tests para los nodos del grafo."""
import pytest
from src.nodes.context_injector import inject_context
from src.nodes.human_review import process_human_review
from langchain_core.messages import HumanMessage


class TestContextInjector:
    """Tests para el nodo de inyección de contexto."""

    def test_existing_user_returns_profile(self):
        """Usuario existente debe retornar perfil completo."""
        state = {"user_id": "usr_001", "messages": []}
        result = inject_context(state)

        assert "user_profile" in result
        assert "Ana García" in result["user_profile"]
        assert "deportivo" in result["user_profile"].lower()

    def test_nonexistent_user_returns_generic(self):
        """Usuario inexistente debe retornar perfil genérico."""
        state = {"user_id": "usr_999", "messages": []}
        result = inject_context(state)

        assert "user_profile" in result
        assert "nuevo" in result["user_profile"].lower()

    def test_user_with_history(self):
        """Usuario con historial debe incluirlo en perfil."""
        state = {"user_id": "usr_001", "messages": []}
        result = inject_context(state)

        assert "Nike Pegasus" in result["user_profile"]


class TestHumanReview:
    """Tests para el nodo de revisión humana."""

    def test_approve_continues_to_agent(self):
        """Aprobación debe continuar al sales_agent."""
        state = {"human_feedback": "aprobar", "messages": []}
        result = process_human_review(state)

        assert result["next_node"] == "sales_agent"
        assert result["safety_status"] == "safe"

    def test_reject_ends_conversation(self):
        """Rechazo debe terminar la conversación."""
        state = {"human_feedback": "rechazar", "messages": []}
        result = process_human_review(state)

        assert result["next_node"] == "end"

    def test_edit_replaces_message(self):
        """Edición debe agregar mensaje alternativo."""
        state = {"human_feedback": "Busco zapatos formales", "messages": []}
        result = process_human_review(state)

        assert result["next_node"] == "sales_agent"
        assert len(result["messages"]) == 1
        assert "formales" in result["messages"][0].content
