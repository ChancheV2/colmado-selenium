"""Levanta la app en http://127.0.0.1:5000 para usarla a mano."""
from app.app import create_app

if __name__ == "__main__":
    create_app().run(debug=True, port=5000)
