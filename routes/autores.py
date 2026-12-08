# Implementacao: Jordana Moreira Lopes - CRUD de autores e controle de perfil
from functools import wraps

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, jwt_required

from database import get_db_connection

autores_bp = Blueprint("autores", __name__, url_prefix="/autores")


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        claims = get_jwt()
        if claims.get("perfil") != "administrador":
            return jsonify({
                "erro": "Acesso negado. Apenas administradores podem executar esta operacao."
            }), 403
        return fn(*args, **kwargs)

    return wrapper


@autores_bp.route("", methods=["GET"])
def listar_autores():
    conn = get_db_connection()
    try:
        autores = conn.execute(
            "SELECT id, nome, nacionalidade FROM autores ORDER BY id ASC"
        ).fetchall()
        return jsonify({
            "total": len(autores),
            "autores": [dict(autor) for autor in autores],
        }), 200
    finally:
        conn.close()


@autores_bp.route("/<int:autor_id>", methods=["GET"])
def obter_autor(autor_id):
    conn = get_db_connection()
    try:
        autor = conn.execute(
            "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
            (autor_id,),
        ).fetchone()

        if not autor:
            return jsonify({"erro": f"Autor com id {autor_id} nao encontrado."}), 404

        return jsonify({"autor": dict(autor)}), 200
    finally:
        conn.close()


@autores_bp.route("", methods=["POST"])
@admin_required
def criar_autor():
    data = request.get_json(silent=True) or {}
    nome = (data.get("nome") or "").strip()
    nacionalidade = data.get("nacionalidade")

    if not nome:
        return jsonify({"erro": "O campo 'nome' e obrigatorio."}), 400

    if nacionalidade is not None:
        nacionalidade = str(nacionalidade).strip() or None

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
            (nome, nacionalidade),
        )
        conn.commit()
        novo_id = cursor.lastrowid

        autor = conn.execute(
            "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
            (novo_id,),
        ).fetchone()

        return jsonify({
            "mensagem": "Autor cadastrado com sucesso.",
            "autor": dict(autor),
        }), 201
    finally:
        conn.close()


@autores_bp.route("/<int:autor_id>", methods=["PUT"])
@admin_required
def atualizar_autor(autor_id):
    data = request.get_json(silent=True) or {}

    conn = get_db_connection()
    try:
        autor_existente = conn.execute(
            "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
            (autor_id,),
        ).fetchone()

        if not autor_existente:
            return jsonify({"erro": f"Autor com id {autor_id} nao encontrado."}), 404

        nome = (data.get("nome") if "nome" in data else autor_existente["nome"])
        nome = (nome or "").strip()
        if not nome:
            return jsonify({"erro": "O campo 'nome' nao pode ser vazio."}), 400

        if "nacionalidade" in data:
            nacionalidade = (
                str(data["nacionalidade"]).strip() or None
                if data["nacionalidade"] is not None
                else None
            )
        else:
            nacionalidade = autor_existente["nacionalidade"]

        conn.execute(
            "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
            (nome, nacionalidade, autor_id),
        )
        conn.commit()

        autor_atualizado = conn.execute(
            "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
            (autor_id,),
        ).fetchone()

        return jsonify({
            "mensagem": "Autor atualizado com sucesso.",
            "autor": dict(autor_atualizado),
        }), 200
    finally:
        conn.close()


@autores_bp.route("/<int:autor_id>", methods=["DELETE"])
@admin_required
def excluir_autor(autor_id):
    conn = get_db_connection()
    try:
        autor = conn.execute(
            "SELECT id FROM autores WHERE id = ?",
            (autor_id,),
        ).fetchone()

        if not autor:
            return jsonify({"erro": f"Autor com id {autor_id} nao encontrado."}), 404

        conn.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
        conn.commit()

        return jsonify({
            "mensagem": f"Autor com id {autor_id} excluido com sucesso."
        }), 200
    finally:
        conn.close()
