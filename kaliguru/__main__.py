from .main import app, init_db
import sys

if __name__ == "__main__":
    init_db()
    app()
