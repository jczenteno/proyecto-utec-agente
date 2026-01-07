import os
import json
import logging
from pathlib import Path
from typing import List, Dict, Any

# ============================================================
# RUTAS CENTRALIZADAS
# ============================================================
DATA_DIR = Path(__file__).parent
SESSIONS_FILE = DATA_DIR / "user_sessions.json"
CHECKPOINTS_DIR = DATA_DIR / "checkpoints"


def ensure_directories() -> None:
    """
    Crea directorios necesarios si no existen.
    
    Importante: LangGraph's SqliteSaver fallará si el directorio
    padre no existe, aunque crea el .sqlite automáticamente.
    """
    CHECKPOINTS_DIR.mkdir(parents=True, exist_ok=True)
    logging.info(f"✓ Directorio de checkpoints: {CHECKPOINTS_DIR}")


def save_cart(user_id: str, cart: List[Dict[str, Any]]) -> bool:
    """
    Persiste el carrito de un usuario en JSON.
    
    Args:
        user_id: Identificador del usuario (ej: "usr_001")
        cart: Lista de CartItem como diccionarios
        
    Returns:
        True si se guardó correctamente, False en caso de error
        
    Ejemplo:
        >>> save_cart("usr_001", [{"product_id": 101, "quantity": 2}])
        True
    """
    try:
        # Cargar datos existentes o inicializar vacío
        data = {}
        if SESSIONS_FILE.exists():
            with open(SESSIONS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
        
        # Actualizar carrito del usuario
        data[user_id] = {"cart": cart, "updated_at": str(Path.cwd())}
        
        # Guardar con formato legible
        with open(SESSIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logging.info(f"💾 Carrito guardado: {user_id} ({len(cart)} items)")
        return True
        
    except Exception as e:
        logging.error(f"❌ Error guardando carrito: {e}")
        return False


def load_cart(user_id: str) -> List[Dict[str, Any]]:
    """
    Carga el carrito de un usuario desde JSON.
    
    Args:
        user_id: Identificador del usuario
        
    Returns:
        Lista de items del carrito (vacía si no existe o hay error)
        
    Comportamiento fail-safe:
        - Archivo no existe → retorna []
        - Archivo corrupto → retorna []
        - Usuario no existe → retorna []
    """
    try:
        if not SESSIONS_FILE.exists():
            return []
        
        with open(SESSIONS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        cart = data.get(user_id, {}).get("cart", [])
        logging.info(f"📂 Carrito cargado: {user_id} ({len(cart)} items)")
        return cart
        
    except json.JSONDecodeError:
        logging.warning(f"⚠️ Archivo corrupto, retornando carrito vacío")
        return []
    except Exception as e:
        logging.error(f"❌ Error cargando carrito: {e}")
        return []
