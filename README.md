<!-- Autor: Jordana Moreira Lopes -->
# API REST de Gerenciamento de Biblioteca

API desenvolvida em **Python**, **Flask** e **SQLite**, com modularização em **Blueprints**, autenticação via **JWT** (`Flask-JWT-Extended`), hash de senhas (`Werkzeug`) e controle de acesso por perfil (`usuario` e `administrador`).

## Estrutura do Projeto

```text
biblioteca_api/
├── app.py
├── database.py
├── biblioteca.db
├── requirements.txt
├── README.md
└── routes/
    ├── __init__.py
    ├── autores.py
    ├── livros.py
    └── auth.py
```

## Instalação e Execução

1. Crie e ative um ambiente virtual:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   venv\Scripts\activate     # Windows
   ```

2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

3. Inicie a aplicação:
   ```bash
   python app.py
   ```

A API estará disponível em `http://127.0.0.1:5000`.

## Endpoints Principais

### Autenticação
- `POST /cadastro` — Cadastra um novo usuário (`usuario` ou `administrador`)
- `POST /login` — Autentica o usuário e retorna o `access_token` JWT
- `GET /perfil` — Retorna os dados do usuário autenticado (requer token JWT)

### Autores
- `GET /autores` — Lista todos os autores
- `GET /autores/<id>` — Consulta um autor específico
- `POST /autores` — Cadastra um novo autor (apenas `administrador`)
- `PUT /autores/<id>` — Atualiza um autor existente (apenas `administrador`)
- `DELETE /autores/<id>` — Exclui um autor existente (apenas `administrador`)

### Livros
- `GET /livros` — Lista todos os livros com os dados dos respectivos autores (`INNER JOIN`)
- `GET /livros/<id>` — Consulta um livro específico com os dados do autor (`INNER JOIN`)
- `POST /livros` — Cadastra um novo livro vinculado a um autor existente (apenas `administrador`)
- `PUT /livros/<id>` — Atualiza um livro existente (apenas `administrador`)
- `DELETE /livros/<id>` — Exclui um livro existente (apenas `administrador`)
