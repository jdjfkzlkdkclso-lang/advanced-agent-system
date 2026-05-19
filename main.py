#!/data/data/com.termux/files/usr/bin/python3
import asyncio, json, sqlite3, os, signal, sys, time, logging
from pathlib import Path
import websockets
from websockets.asyncio.server import serve

BASE_DIR = Path(__file__).parent.resolve()
DB_PATH = BASE_DIR / "data" / "agent_memory.db"
WS_HOST = "0.0.0.0"
WS_PORT = 8765

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] [%(levelname)-8s] %(message)s', handlers=[logging.FileHandler(BASE_DIR / "agent_core.log"), logging.StreamHandler(sys.stdout)])
logger = logging.getLogger("AdvancedAgentCore")

class AgentMemory:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        self._init_db()
    
    def _init_db(self):
        try:
            self.conn = sqlite3.connect(str(self.db_path), isolation_level=None)
            self.conn.execute("PRAGMA journal_mode=WAL;")
            self.conn.execute('''CREATE TABLE IF NOT EXISTS interactions (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp REAL NOT NULL, user_input TEXT NOT NULL, agent_response TEXT NOT NULL, action_type TEXT NOT NULL, duration_ms REAL)''')
            self.conn.commit()
            logger.info(f"Memoria inicializada: {self.db_path}")
        except sqlite3.Error as e:
            logger.critical(f"Error fatal en BD: {e}")
            sys.exit(1)
    
    def save_interaction(self, user_input, response_dict, action_type, start_time):
        if self.conn:
            try:
                self.conn.execute("INSERT INTO interactions (timestamp, user_input, agent_response, action_type, duration_ms) VALUES (?, ?, ?, ?, ?)", 
                (time.time(), user_input, json.dumps(response_dict), action_type, (time.time() - start_time) * 1000))
                self.conn.commit()
            except sqlite3.Error as e:
                logger.error(f"Error guardando interacción: {e}")

class AdvancedAgentCore:
    def __init__(self):
        self.memory = AgentMemory(DB_PATH)
        self.start_time = time.time()
        logger.info(f"Núcleo del agente operativo. PID: {os.getpid()}")
    
    async def process_message(self, message_str: str) -> dict:
        start_time = time.time()
        try:
            data = json.loads(message_str)
            action = data.get("action", "unknown")
            payload = data.get("payload", {})
            
            action_map = {
                "ping": lambda: {"status": "success", "message": "pong", "uptime_seconds": time.time() - self.start_time, "timestamp": time.time()},
                "system_status": lambda: {"status": "success", "platform": os.uname().machine, "python_version": sys.version.split()[0], "memory_usage": "N/A"},
                "analyze": lambda: {"status": "success", "analysis": f"Pre-análisis de '{payload.get('text', '')}'. Longitud: {len(payload.get('text', ''))} caracteres."},
                "shutdown": lambda: self._graceful_shutdown()
            }
            
            response = action_map[action]() if action == "shutdown" else action_map.get(action, lambda: {"status": "error", "message": f"Acción '{action}' no reconocida."})()
            self.memory.save_interaction(message_str, response, action, start_time)
            return response
        
        except json.JSONDecodeError:
            return {"status": "error", "message": "Formato JSON inválido."}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def _graceful_shutdown(self):
        logger.info("Comando de apagado recibido. Finalizando...")
        if self.memory.conn:
            self.memory.conn.close()
        return {"status": "success", "message": "Apagando sistema."}

async def websocket_handler(websocket):
    client = websocket.remote_address
    logger.info(f"Conexión establecida: {client}")
    try:
        async for raw_message in websocket:
            response = await agent_core.process_message(raw_message)
            await websocket.send(json.dumps(response))
    except websockets.exceptions.ConnectionClosed as e:
        logger.info(f"Conexión cerrada: {client} (código: {e.code})")

async def main():
    global agent_core
    agent_core = AdvancedAgentCore()
    logger.info(f"Iniciando servidor WebSocket en {WS_HOST}:{WS_PORT}")
    async with serve(websocket_handler, WS_HOST, WS_PORT) as server:
        logger.info("Servidor en ejecución. Presiona Ctrl+C para detener.")
        await server.serve_forever()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Servidor detenido por el usuario.")
