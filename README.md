# Advanced Agent System

Agente autónomo minimalista basado en WebSocket para ejecución en dispositivos móviles (Termux) sin dependencias en la nube.

## Características

- Servidor WebSocket asincrónico (Python 3.10+)
- Persistencia SQLite con WAL mode para operaciones concurrentes
- Logging dual (archivo + consola)
- Auditoría completa de interacciones
- Extensible mediante action_map
- Zero cloud, zero cost operativo

## Requisitos

- Python 3.10+
- websockets>=13.0

## Instalación

```bash
cd ~/advanced_agent_repo
pip install -r requirements.txt
