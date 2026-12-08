# Autor do modulo: Jordana Moreira Lopes - CRUD de livros com JOIN e validacao de autor
from flask import Blueprint, jsonify, request

from database import get_db_connection
from routes.autores import admin_required

livros_bp = Blueprint("livros", __name__, url_prefix="/livros")


def _validar_ano(ano):
    if ano is None:
        return True, None
    if isinstance(ano, bool) or not isinstance(ano, int):
        try:
            ano_int = int(ano)
        except (TypeError, ValueError):
            return False, "O campo 'ano' deve ser um numero inteiro."
    else:
        ano_int = ano
    return True, ano_int


def _formatar_livro_com_autor(row):
    return {
        "id": row["id"],
        "titulo": row["titulo"],
        "ano": row["ano"],
        "autor_id": row["autor_id"],
        "autor": {
            "id": row["autor_id"],
            "nome": row["autor_nome"],
            "nacionalidade": row["autor_nacionalidade"],
        },
    }


@livros_bp.route("", methods=["GET"])
def listar_livros():
    conn = get_db_connection()
    try:
        rows = conn.execute("""
            SELECT
                l.id,
                l.titulo,
                l.ano,
                l.autor_id,
                a.nome AS autor_nome,
                a.nacionalidade AS autor_nacionalidade
            FROM livros l
            INNER JOIN autores a ON l.autor_id = a.id
            ORDER BY l.id ASC
        """).fetchall()

        livros = [_formatar_livro_com_autor(row) for row in rows]
        return jsonify({
            "total": len(livros),
            "livros": livros,
        }), 200
    finally:
        conn.close()


@livros_bp.route("/<int:livro_id>", methods=["GET"])
def obter_livro(livro_id):
    conn = get_db_connection()
    try:
        row = conn.execute("""
            SELECT
                l.id,
                l.titulo,
                l.ano,
                l.autor_id,
                a.nome AS autor_nome,
                a.nacionalidade AS autor_nacionalidade
            FROM livros l
            INNER JOIN autores a ON l.autor_id = a.id
            WHERE l.id = ?
        """, (livro_id,)).fetchone()

        if not row:
            return jsonify({"erro": f"Livro com id {livro_id} nao encontrado."}), 404

        return jsonify({"livro": _formatar_livro_com_autor(row)}), 200
    finally:
        conn.close()


@livros_bp.route("", methods=["POST"])
@admin_required
def criar_livro():
    data = request.get_json(silent=True) or {}

    titulo = (data.get("titulo") or "").strip()
    autor_id = data.get("autor_id")
    ano = data.get("ano")

    if not titulo or autor_id is None:
        return jsonify({
            "erro": "Campos obrigatorios ausentes: 'titulo' e 'autor_id' sao obrigatorios."
        }), 400

    try:
        autor_id_int = int(autor_id)
    except (TypeError, ValueError):
        return jsonify({"erro": "O campo 'autor_id' deve ser um inteiro valido."}), 400

    ano_valido, ano_ou_erro = _validar_ano(ano)
    if not ano_valido:
        return jsonify({"erro": ano_ou_erro}), 400

    conn = get_db_connection()
    try:
        autor = conn.execute(
            "SELECT id FROM autores WHERE id = ?",
            (autor_id_int,),
        ).fetchone()

        if not autor:
            return jsonify({
                "erro": f"Autor com id {autor_id_int} nao existe. Cadastre o autor antes de vincular o livro."
            }), 404

        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
            (titulo, ano_ou_erro, autor_id_int),
        )
        conn.commit()
        novo_id = cursor.lastrowid

        row = conn.execute("""
            SELECT
                l.id,
                l.titulo,
                l.ano,
                l.autor_id,
                a.nome AS autor_nome,
                a.nacionalidade AS autor_nacionalidade
            FROM livros l
            INNER JOIN autores a ON l.autor_id = a.id
            WHERE l.id = ?
        """, (novo_id,)).fetchone()

        return jsonify({
            "mensagem": "Livro cadastrado com sucesso.",
            "livro": _formatar_livro_com_autor(row),
        }), 201
    finally:
        conn.close()


@livros_bp.route("/<int:livro_id>", methods=["PUT"])
@admin_required
def atualizar_livro(livro_id):
    data = request.get_json(silent=True) or {}

    conn = get_db_connection()
    try:
        livro_existente = conn.execute(
            "SELECT id, titulo, ano, autor_id FROM livros WHERE id = ?",
            (livro_id,),
        ).fetchone()

        if not livro_existente:
            return jsonify({"erro": f"Livro com id {livro_id} nao encontrado."}), 404

        titulo = data.get("titulo") if "titulo" in data else livro_existente["titulo"]
        titulo = (titulo or "").strip()
        if not titulo:
            return jsonify({"erro": "O campo 'titulo' nao pode ser vazio."}), 400

        if "autor_id" in data:
            try:
                autor_id_int = int(data["autor_id"])
            except (TypeError, ValueError):
                return jsonify({"erro": "O campo 'autor_id' deve ser um inteiro valido."}), 400
        else:
            autor_id_int = livro_existente["autor_id"]

        autor = conn.execute(
            "SELECT id FROM autores WHERE id = ?",
            (autor_id_int,),
        ).fetchone()

        if not autor:
            return jsonify({
                "erro": f"Autor com id {autor_id_int} nao encontrado."
            }), 404

        ano_bruto = data.get("ano") if "ano" in data else livro_existente["ano"]
        ano_valido, ano_ou_erro = _validar_ano(ano_bruto)
        if not ano_valido:
            return jsonify({"erro": ano_ou_erro}), 400

        conn.execute(
            "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
            (titulo, ano_ou_erro, autor_id_int, livro_id),
        )
        conn.commit()

        row = conn.execute("""
            SELECT
                l.id,
                l.titulo,
                l.ano,
                l.autor_id,
                a.nome AS autor_nome,
                a.nacionalidade AS autor_nacionalidade
            FROM livros l
            INNER JOIN autores a ON l.autor_id = a.id
            WHERE l.id = ?
        """, (livro_id,)).fetchone()

        return jsonify({
            "mensagem": "Livro atualizado com sucesso.",
            "livro": _formatar_livro_com_autor(row),
        }), 200
    finally:
        conn.close()


@livros_bp.route("/<int:livro_id>", methods=["DELETE"])
@admin_required
def excluir_livro(livro_id):
    conn = get_db_connection()
    try:
        livro = conn.execute(
            "SELECT id FROM livros WHERE id = ?",
            (livro_id,),
        ).fetchone()

        if not livro:
            return jsonify({"erro": f"Livro com id {livro_id} nao encontrado."}), 404

        conn.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
        conn.commit()

        return jsonify({
            "mensagem": f"Livro com id {livro_id} excluido com sucesso."
        }), 200
    finally:
        conn.close()
