"""Entry point. Uso: python app.py"""
from src.app_factory import create_app
from src.config.settings import Settings

app = create_app()

if __name__ == "__main__":
    print(f"Servidor em http://{Settings.HOST}:{Settings.PORT}")
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
