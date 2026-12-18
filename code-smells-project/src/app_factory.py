"""Composition root: monta config, banco, rotas e middlewares."""
import logging

from flask import Flask
from flask_cors import CORS

from src.config.settings import Settings
from src.database.connection import init_db
from src.middlewares.error_handler import register_error_handlers
from src.views import register_routes


def create_app():
    logging.basicConfig(level=logging.INFO)
    app = Flask(__name__)
    app.config["SECRET_KEY"] = Settings.SECRET_KEY
    app.config["DEBUG"] = Settings.DEBUG
    app.config["DB_PATH"] = Settings.DB_PATH
    CORS(app, origins=Settings.CORS_ORIGINS)
    init_db(app)
    register_routes(app)
    register_error_handlers(app)
    return app
