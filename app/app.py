import os
from datetime import date
from decimal import Decimal, InvalidOperation
from flask import Flask, jsonify, redirect, render_template, request, url_for, flash
import psycopg2
from psycopg2.extras import RealDictCursor
import requests

BCB_DASFN_MASTER_URL = (
    "https://olinda.bcb.gov.br/olinda/servico/DASFN/versao/v1/odata/Recursos"
    "?$filter=CnpjInstituicao\%20eq\%20'33923798000100'&$format=json"
)

STATUS_OPCOES = ["ATIVO", "EM_LIQUIDACAO", "ARQUIVADO", "EM_REVISAO"]

CATEGORIAS_OPCOES = [
    "Pilar 3",
    "Canais de Atendimento",
    "Tarifas e Produtos",
    "Indicadores IF.data",
    "Liquidação Extrajudicial",
]

FALLBACK_DADOS_MASTER = [
    {
        "titulo": "SFN - Banco Master: Tabelas do Relatório de Pilar 3",
        "categoria": "Pilar 3",
        "url_origem": "https://dadosabertos.bcb.gov.br/dataset/ir-33923798000100",
        "valor_referencia": Decimal("91200.00"),
        "data_referencia": date(2025, 6, 30),
        "status": "EM_LIQUIDACAO",
    },
    {
        "titulo": "Ato do Presidente do BCB nº 1.369 — Liquidação Extrajudicial",
        "categoria": "Liquidação Extrajudicial",
        "url_origem": "https://www.bcb.gov.br/detalhenoticia/20936/nota",
        "valor_referencia": Decimal("76100.00"),
        "data_referencia": date(2025, 11, 18),
        "status": "EM_LIQUIDACAO",
    },
    {
        "titulo": "Catálogo DASFN — Metadados de Dados Abertos (CNPJ 33.923.798/0001-00)",
        "categoria": "Canais de Atendimento",
        "url_origem": "https://dadosabertos.bcb.gov.br/dataset/ir-33923798000100",
        "valor_referencia": Decimal("1.00"),
        "data_referencia": date(2025, 12, 1),
        "status": "ARQUIVADO",
    },
]


class PostgresRepository:
    def __init__(self, dsn_provider):
        self._dsn_provider = dsn_provider

    def _connect(self):
        dsn = self._dsn_provider()
        if not dsn:
            raise RuntimeError("Variável AIVEN_DB_URL não configurada.")
        return psycopg2.connect(dsn, connect_timeout=5, cursor_factory=RealDictCursor)

    def init_db(self):
        sql = """
        CREATE TABLE IF NOT EXISTS recursos_banco_master (
            id SERIAL PRIMARY KEY,
            titulo VARCHAR(200) NOT NULL,
            categoria VARCHAR(100) NOT NULL,
            url_origem TEXT NOT NULL,
            valor_referencia NUMERIC(15, 2) NOT NULL DEFAULT 0.00,
            data_referencia DATE NOT NULL,
            status VARCHAR(40) NOT NULL,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
            conn.commit()

    def healthcheck(self):
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                cur.fetchone()
        return True

    def list_all(self):
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, titulo, categoria, url_origem,
                           valor_referencia, data_referencia, status
                    FROM recursos_banco_master
                    ORDER BY data_referencia DESC, id DESC;
                    """
                )
                return list(cur.fetchall())

    def get_by_id(self, item_id):
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, titulo, categoria, url_origem,
                           valor_referencia, data_referencia, status
                    FROM recursos_banco_master
                    WHERE id = %s;
                    """,
                    (item_id,),
                )
                return cur.fetchone()

    def create(self, data):
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO recursos_banco_master
                        (titulo, categoria, url_origem, valor_referencia, data_referencia, status)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id;
                    """,
                    (
                        data["titulo"],
                        data["categoria"],
                        data["url_origem"],
                        data["valor_referencia"],
                        data["data_referencia"],
                        data["status"],
                    ),
                )
                new_id = cur.fetchone()["id"]
            conn.commit()
            return new_id

    def update(self, item_id, data):
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE recursos_banco_master
                    SET titulo = %s,
                        categoria = %s,
                        url_origem = %s,
                        valor_referencia = %s,
                        data_referencia = %s,
                        status = %s
                    WHERE id = %s;
                    """,
                    (
                        data["titulo"],
                        data["categoria"],
                        data["url_origem"],
                        data["valor_referencia"],
                        data["data_referencia"],
                        data["status"],
                        item_id,
                    ),
                )
                updated = cur.rowcount > 0
            conn.commit()
            return updated

    def delete(self, item_id):
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM recursos_banco_master WHERE id = %s;", (item_id,)
                )
                deleted = cur.rowcount > 0
            conn.commit()
            return deleted


def validar_formulario(form):
    titulo = (form.get("titulo") or "").strip()
    categoria = (form.get("categoria") or "").strip()
    url_origem = (form.get("url_origem") or "").strip()
    valor_raw = (form.get("valor_referencia") or "").strip().replace(",", ".")
    data_raw = (form.get("data_referencia") or "").strip()
    status = (form.get("status") or "").strip()

    erros = []
    if not titulo:
        erros.append("O título do recurso é obrigatório.")
    if not categoria:
        erros.append("A categoria regulatória é obrigatória.")
    if not url_origem.startswith(("http://", "https://")):
        erros.append("A URL de origem deve começar com http:// ou https://.")

    try:
        valor_referencia = Decimal(valor_raw)
    except (InvalidOperation, ValueError):
        valor_referencia = Decimal("0.00")
        erros.append("O valor de referência deve ser um número válido.")

    try:
        data_referencia = date.fromisoformat(data_raw)
    except ValueError:
        data_referencia = None
        erros.append("A data de referência deve estar no formato AAAA-MM-DD.")

    if status not in STATUS_OPCOES:
        erros.append("Status inválido.")

    dados = {
        "titulo": titulo,
        "categoria": categoria,
        "url_origem": url_origem,
        "valor_referencia": valor_referencia,
        "data_referencia": data_referencia,
        "status": status,
    }
    return dados, erros


def buscar_dados_bcb_master():
    try:
        resp = requests.get(BCB_DASFN_MASTER_URL, timeout=8)
        resp.raise_for_status()
        itens = resp.json().get("value", [])
        if itens:
            resultados = []
            for item in itens[:10]:
                titulo = (
                    item.get("Api")
                    or item.get("Recurso")
                    or "Recurso DASFN - Banco Master"
                )
                versao = item.get("Versao") or "1"
                url_recurso = (
                    item.get("UrlDados")
                    or item.get("Url")
                    or "https://dadosabertos.bcb.gov.br/dataset/ir-33923798000100"
                )
                try:
                    valor_num = Decimal(str(versao).replace("v", ""))
                except InvalidOperation:
                    valor_num = Decimal("1.00")

                resultados.append(
                    {
                        "titulo": f"{titulo} (v{versao})"[:200],
                        "categoria": "Pilar 3" if "pilar" in titulo.lower() else "Canais de Atendimento",
                        "url_origem": url_recurso,
                        "valor_referencia": valor_num,
                        "data_referencia": date(2025, 12, 1),
                        "status": "EM_LIQUIDACAO",
                    }
                )
            return resultados, "API oficial DASFN/BCB"
    except Exception:
        pass
    return FALLBACK_DADOS_MASTER, "base pública oficial do BCB (fallback)"


def create_app(repo=None):
    app = Flask(__name__)
    app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-in-render")

    if repo is None:
        repo = PostgresRepository(lambda: os.environ.get("AIVEN_DB_URL"))
        try:
            repo.init_db()
        except Exception:
            pass

    app.config["REPO"] = repo

    @app.route("/healthz")
    def healthz():
        try:
            app.config["REPO"].healthcheck()
            return jsonify({"status": "ok", "database": "connected"}), 200
        except Exception as exc:
            return (
                jsonify({"status": "error", "database": "disconnected", "detail": str(exc)}),
                503,
            )

    @app.route("/")
    def index():
        try:
            app.config["REPO"].init_db()
            registros = app.config["REPO"].list_all()
            erro_db = None
        except Exception as exc:
            registros = []
            erro_db = f"Erro ao consultar o banco PostgreSQL: {exc}"
        return render_template("index.html", registros=registros, erro_db=erro_db)

    @app.route("/novo", methods=["GET", "POST"])
    def novo():
        if request.method == "POST":
            dados, erros = validar_formulario(request.form)
            if erros:
                for erro in erros:
                    flash(erro, "erro")
                return render_template(
                    "form.html",
                    acao="Novo Registro",
                    item=request.form,
                    status_opcoes=STATUS_OPCOES,
                    categorias_opcoes=CATEGORIAS_OPCOES,
                ), 400
            app.config["REPO"].create(dados)
            flash("Registro de dado aberto criado com sucesso!", "sucesso")
            return redirect(url_for("index"))

        return render_template(
            "form.html",
            acao="Novo Registro",
            item={},
            status_opcoes=STATUS_OPCOES,
            categorias_opcoes=CATEGORIAS_OPCOES,
        )

    @app.route("/editar/<int:item_id>", methods=["GET", "POST"])
    def editar(item_id):
        item = app.config["REPO"].get_by_id(item_id)
        if not item:
            flash("Registro não encontrado.", "erro")
            return redirect(url_for("index"))

        if request.method == "POST":
            dados, erros = validar_formulario(request.form)
            if erros:
                for erro in erros:
                    flash(erro, "erro")
                return render_template(
                    "form.html",
                    acao="Editar Registro",
                    item={**dict(request.form), "id": item_id},
                    status_opcoes=STATUS_OPCOES,
                    categorias_opcoes=CATEGORIAS_OPCOES,
                ), 400
            app.config["REPO"].update(item_id, dados)
            flash("Registro atualizado com sucesso!", "sucesso")
            return redirect(url_for("index"))

        return render_template(
            "form.html",
            acao="Editar Registro",
            item=item,
            status_opcoes=STATUS_OPCOES,
            categorias_opcoes=CATEGORIAS_OPCOES,
        )

    @app.route("/excluir/<int:item_id>", methods=["POST"])
    def excluir(item_id):
        app.config["REPO"].delete(item_id)
        flash("Registro excluído com sucesso!", "sucesso")
        return redirect(url_for("index"))

    @app.route("/sincronizar-bcb", methods=["POST"])
    def sincronizar_bcb():
        itens, origem = buscar_dados_bcb_master()
        existentes = {r["titulo"] for r in app.config["REPO"].list_all()}
        inseridos = 0
        for item in itens:
            if item["titulo"] not in existentes:
                app.config["REPO"].create(item)
                inseridos += 1
        flash(f"Sincronização concluída ({origem}): {inseridos} novo(s) registro(s).", "sucesso")
        return redirect(url_for("index"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))