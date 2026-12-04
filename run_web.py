"""Launch VAI locally on http://127.0.0.1:8080."""
from app.web.server import run_server

if __name__ == "__main__":
    run_server("127.0.0.1", 8080)
