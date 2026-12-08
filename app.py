# Aplicacao principal: Jordana Moreira Lopes - API REST de Biblioteca (Flask + SQLite + JWT)
import os
from datetime import timedelta

from flask import Flask, jsonify
from flask_jwt_extended import JWTManager

from database import init_db
from routes import register_blueprints


def create_app():
    app = Flask(__name__)

    app.config["JWT_SECRET_KEY"] = os.environ.get(
        "JWT_SECRET_KEY", "chave-secreta-biblioteca-jwt-2026"
    )
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=2)
    app.config["JSON_SORT_KEYS"] = False

    init_db()
    register_blueprints(app)

    jwt = JWTManager(app)

    @jwt.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({
            "erro": "Token JWT ausente ou invalido.",
            "detalhes": reason,
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({
            "erro": "Token JWT invalido.",
            "detalhes": reason,
        }), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "erro": "Token JWT expirado."
        }), 401

    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({"erro": "Recurso ou rota nao encontrada."}), 404

    @app.errorhandler(405)
    def method_not_allowed_error(error):
        return jsonify({"erro": "Metodo HTTP nao permitido para esta rota."}), 405

    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({"erro": "Erro interno do servidor."}), 500

    @app.route("/", methods=["GET"])
    def index():
        return jsonify({
            "mensagem": "API REST de Biblioteca ativa.",
            "rotas_principais": ["/cadastro", "/login", "/perfil", "/autores", "/livros"],
        }), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
