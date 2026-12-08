# Responsavel: Jordana Moreira Lopes - Registro central de Blueprints da API
from routes.auth import auth_bp
from routes.autores import autores_bp
from routes.livros import livros_bp


def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)
