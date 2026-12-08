# Desenvolvido por: Jordana Moreira Lopes - Rotas de autenticacao e perfil com JWT
from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db_connection

auth_bp = Blueprint("auth", __name__)

PERFIS_VALIDOS = {"usuario", "administrador"}


@auth_bp.route("/cadastro", methods=["POST"])
def cadastrar_usuario():
    data = request.get_json(silent=True) or {}

    nome = (data.get("nome") or "").strip()
    email = (data.get("email") or "").strip().lower()
    senha = data.get("senha") or ""
    perfil = (data.get("perfil") or "usuario").strip().lower()

    if not nome or not email or not senha:
        return jsonify({
            "erro": "Campos obrigatorios ausentes: 'nome', 'email' e 'senha' sao obrigatorios."
        }), 400

    if perfil not in PERFIS_VALIDOS:
        return jsonify({
            "erro": "Perfil invalido. Use 'usuario' ou 'administrador'."
        }), 400

    senha_hash = generate_password_hash(senha)

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, perfil),
        )
        conn.commit()
        usuario_id = cursor.lastrowid

        return jsonify({
            "mensagem": "Usuario cadastrado com sucesso.",
            "usuario": {
                "id": usuario_id,
                "nome": nome,
                "email": email,
                "perfil": perfil,
            },
        }), 201
    except Exception as exc:
        if "UNIQUE constraint failed: usuarios.email" in str(exc):
            return jsonify({"erro": "Ja existe um usuario cadastrado com este e-mail."}), 409
        return jsonify({"erro": "Erro ao cadastrar usuario.", "detalhes": str(exc)}), 500
    finally:
        conn.close()


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = (data.get("email") or "").strip().lower()
    senha = data.get("senha") or ""

    if not email or not senha:
        return jsonify({"erro": "Informe 'email' e 'senha' para realizar login."}), 400

    conn = get_db_connection()
    try:
        usuario = conn.execute(
            "SELECT id, nome, email, senha, perfil FROM usuarios WHERE email = ?",
            (email,),
        ).fetchone()

        if not usuario or not check_password_hash(usuario["senha"], senha):
            return jsonify({"erro": "Credenciais invalidas."}), 401

        access_token = create_access_token(
            identity=str(usuario["id"]),
            additional_claims={
                "nome": usuario["nome"],
                "email": usuario["email"],
                "perfil": usuario["perfil"],
            },
        )

        return jsonify({
            "mensagem": "Login realizado com sucesso.",
            "access_token": access_token,
            "tipo_token": "Bearer",
            "usuario": {
                "id": usuario["id"],
                "nome": usuario["nome"],
                "email": usuario["email"],
                "perfil": usuario["perfil"],
            },
        }), 200
    finally:
        conn.close()


@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    usuario_id = get_jwt_identity()
    claims = get_jwt()

    conn = get_db_connection()
    try:
        usuario = conn.execute(
            "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
            (usuario_id,),
        ).fetchone()

        if not usuario:
            return jsonify({"erro": "Usuario autenticado nao encontrado."}), 404

        return jsonify({
            "perfil": {
                "id": usuario["id"],
                "nome": usuario["nome"],
                "email": usuario["email"],
                "perfil": usuario["perfil"],
                "claims_jwt": {
                    "perfil": claims.get("perfil"),
                },
            }
        }), 200
    finally:
        conn.close()
