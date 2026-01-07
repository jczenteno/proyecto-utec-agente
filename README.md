# 🛍️ Sistema Agéntico de Ventas "Local & Lean"

Sistema de ventas conversacional implementado con LangGraph, que combina personalización contextual, guardrails de seguridad híbridos, y supervisión humana escalable (HITL).

## ✨ Características Principales

- **🎯 Personalización Contextual**: Adapta respuestas según perfil del usuario (historial, preferencias, presupuesto)
- **🛡️ Guardrails Híbridos**: Protección en dos capas (Regex + LLM) contra inputs maliciosos
- **🔧 Herramientas Inteligentes**: Búsqueda de productos, verificación de stock, gestión de carrito
- **👥 Human-in-the-Loop (HITL)**: Supervisión humana para casos riesgosos
- **💾 Persistencia de Estado**: Carritos en JSON, checkpoints en SQLite
- **🗜️ Optimización de Memoria**: Compresión automática de conversaciones largas

## 📦 Stack Tecnológico

- **Python 3.11+**
- **LangGraph**: Orquestación de grafos de estado
- **LangChain + OpenAI**: Agente conversacional
- **SQLite**: Persistencia de checkpoints HITL
- **100% Local**: Sin infraestructura externa (excepto API de OpenAI)

## 🚀 Inicio Rápido

### 1. Clonar o Descargar

```bash
cd SalesAgent
```

### 2. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar API Key

Edita el archivo `.env` y reemplaza con tu API key de OpenAI:

```env
OPENAI_API_KEY=sk-proj-TU_API_KEY_AQUI
```

### 4. Ejecutar

```bash
python main.py
```

## 📖 Uso del Sistema

### Inicio de Sesión

Al ejecutar `python main.py`, se te pedirá seleccionar un usuario:

- **usr_001** (Ana García): Cliente frecuente, alto presupuesto, estilo deportivo
- **usr_002** (Carlos López): Cliente nuevo, presupuesto medio, estilo casual
- **usr_003** (María Fernández): Cliente ocasional, bajo presupuesto, estilo formal

### Comandos Disponibles

```
Tú: busco zapatillas para correr
🤖 Asistente: [Respuesta personalizada con recomendaciones]

Tú: carrito
📦 Tu carrito: [Lista de productos agregados]

Tú: salir
¡Gracias por tu visita! 👋
```

### Ejemplo de Interacción

```
Tú: Hola, busco zapatillas deportivas

🤖 Asistente: ¡Hola Ana! 👟 Veo que te gustan los productos deportivos.
             Tengo estas opciones para ti:

             1. Zapatillas Running Pro - $89.99 (15 en stock)
             2. Zapatillas Casual Urban - $75.00 (12 en stock)

             ¿Cuál te interesa?

Tú: Me interesan las Running Pro

🤖 Asistente: ¡Excelente elección! Las Zapatillas Running Pro están
             disponibles y cuestan $89.99. ¿Te las agrego al carrito?

Tú: Sí, agrégalas

🤖 Asistente: ✅ Agregado 1x Zapatillas Running Pro al carrito.
             ¿Necesitas algo más?
```

## 🧪 Tests

Ejecutar todos los tests:

```bash
pytest tests/ -v
```

Tests disponibles:

- `test_guardrails.py`: Tests de seguridad (regex + LLM)
- `test_nodes.py`: Tests de nodos del grafo
- `test_tools.py`: Tests de herramientas (search, stock, cart)

**Resultado esperado**: 22 tests pasados ✅

## 🏗️ Arquitectura

### Flujo del Grafo

```
Usuario → ContextInjector → Guardrail → [Decisión]
                                            │
                              ┌─────────────┼─────────────┐
                              ↓             ↓             ↓
                            SAFE         RISKY       VIOLATION
                              │             │             │
                              ↓             ↓             ↓
                        SalesAgent    HumanReview       END
                              │             │
                              ↓             │
                      MemoryOptimizer ←─────┘
                              │
                              ↓
                            END
```

### Componentes Principales

#### Nodos

- **ContextInjector**: Carga perfil del usuario y construye contexto
- **Guardrail**: Clasifica seguridad del input (Regex + LLM)
- **SalesAgent**: Agente principal con acceso a herramientas
- **HumanReview**: Procesa feedback del supervisor (HITL)
- **MemoryOptimizer**: Comprime historial y persiste carrito

#### Herramientas

- **search_products**: Búsqueda por nombre/tags con filtros opcionales
- **check_stock**: Verificación de disponibilidad por ID
- **add_to_cart**: Agregado de productos con validación

## 📁 Estructura del Proyecto

```
SalesAgent/
├── main.py                 # Punto de entrada CLI
├── requirements.txt        # Dependencias
├── .env                    # Configuración (secretos)
│
├── data/                   # Capa de persistencia
│   ├── __init__.py         # Helpers save_cart, load_cart
│   ├── mock_db.py          # Usuarios y productos mock
│   └── checkpoints/        # SQLite checkpoints HITL
│
├── src/                    # Lógica de negocio
│   ├── state.py            # AgentState (esquema central)
│   ├── graph.py            # Construcción del grafo
│   └── nodes/              # Nodos del grafo
│       ├── context_injector.py
│       ├── guardrail.py
│       ├── sales_agent.py
│       ├── human_review.py
│       └── memory_optimizer.py
│
├── tools/                  # Herramientas del agente
│   ├── search_tool.py
│   ├── stock_tool.py
│   └── cart_tool.py
│
└── tests/                  # Tests automatizados
    ├── test_guardrails.py
    ├── test_nodes.py
    └── test_tools.py
```

## 🔒 Seguridad

### Sistema de Guardrails Híbrido

**Capa 1 - Regex (Rápida)**

- Detecta patrones de ataque conocidos
- ~0ms de latencia, sin costo API
- Bloqueo inmediato si detecta amenaza

**Capa 2 - LLM (Inteligente)**

- Clasifica mensajes ambiguos
- ~500ms de latencia, 1 llamada API
- Detecta casos complejos que regex no captura

### Clasificaciones

- **safe**: Mensaje normal, procesar inmediatamente
- **risky**: Requiere supervisión humana (HITL)
- **violation**: Bloqueo inmediato, terminar sesión

## 💾 Persistencia

### Carritos

- Guardados en `data/user_sessions.json`
- Formato legible (JSON con indent)
- Cargados automáticamente al iniciar sesión

### Checkpoints HITL

- SQLite en `data/checkpoints/state.sqlite`
- Permite pausar/reanudar el grafo
- Inyección de feedback humano con `update_state()`

## 🎯 Casos de Uso

### 1. Búsqueda de Productos

```
Usuario: "Busco ropa casual para hombre"
Sistema: [Usa search_products con filtros]
        → Muestra productos relevantes
```

### 2. Verificación de Stock

```
Usuario: "¿Hay stock de las zapatillas Running Pro?"
Sistema: [Usa check_stock(101)]
        → Informa disponibilidad
```

### 3. Agregar al Carrito

```
Usuario: "Agrégalas al carrito"
Sistema: [Usa add_to_cart(101, 1)]
        → Confirma agregado
```

### 4. Supervisión Humana (HITL)

```
Usuario: "Esto es una estafa, denúncienlos"
Sistema: [Guardrail clasifica como "risky"]
        → PAUSA y solicita supervisión
Supervisor: [Revisa y decide: aprobar/rechazar/editar]
Sistema: → Continúa según decisión
```

## 🛠️ Troubleshooting

### Error: "OPENAI_API_KEY no encontrada"

```bash
# Verificar que .env existe y tiene el key
cat .env | grep OPENAI_API_KEY
```

### Tests fallan

```bash
# Reinstalar dependencias
pip install -r requirements.txt --force-reinstall

# Ejecutar tests con más información
pytest tests/ -vv
```

### El agente no usa herramientas

Verificar que:

1. Las tools tienen el decorador `@tool`
2. Los docstrings son descriptivos
3. El system prompt menciona las herramientas

## 📚 Documentación Adicional

Para detalles de implementación completos, consulta [CLAUDE.md](CLAUDE.md), que contiene:

- Decisiones de diseño detalladas
- Instrucciones paso a paso de cada fase
- Ejemplos de código con explicaciones
- Troubleshooting avanzado

## 🤝 Contribuciones

Este es un prototipo educacional. Para extenderlo:

1. Agrega más productos en `data/mock_db.py`
2. Implementa nuevas herramientas en `tools/`
3. Expande patrones de guardrail en `src/nodes/guardrail.py`
4. Agrega tests en `tests/`

## 📄 Licencia

Proyecto educacional - Uso libre para aprendizaje

---

**Desarrollado con** ❤️ **usando LangGraph + Claude Code**
