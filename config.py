from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
DB_PATH = BASE_DIR / "data" / "agent_memory.db"
WS_HOST = "0.0.0.0"
WS_PORT = 8765
LOG_FILE = BASE_DIR / "agent_core.log"

DB_CONFIG = {
    "journal_mode": "WAL",
    "isolation_level": None,
    "timeout": 10.0
}

LOG_CONFIG = {
    "level": "INFO",
    "format": "[%(asctime)s] [%(levelname)-8s] %(message)s"
}
