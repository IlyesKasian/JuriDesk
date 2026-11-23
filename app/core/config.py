import os
from pathlib import Path

# incarcam setarile din fisierul .env daca exista
try:
    from dotenv import load_dotenv
    base_dir = Path(__file__).resolve().parent.parent.parent
    env_path = base_dir / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
    else:
        load_dotenv()
except ImportError:
    # daca lipseste python-dotenv, mergem pe valorile implicite
    pass

# setari conexiune MySQL (valori standard pentru Laragon)
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "juridesk_db")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
