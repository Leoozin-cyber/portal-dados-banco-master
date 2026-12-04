import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

from app import create_app


class InMemoryRepo:
    def __init__(self, healthy=True):
        self.healthy = healthy
        self.items = {}
        self.seq = 1

    def init_db(self):
        if not self.healthy:
            raise RuntimeError("Banco indisponível")

    def healthcheck(self):
        if not self.healthy:
            raise RuntimeError("Conexão recusada")
        return True

    def list_all(self):
        return list(self.items.values())

    def get_by_id(self, item_id):
        return self.items.get(item_id)

    def create(self, data):
        item_id = self.seq
        self.seq += 1
        self.items[item_id] = {"id": item_id, **data}
        return item_id

    def update(self, item_id, data):
        if item_id not in self.items:
            return False
        self.items[item_id] = {"id": item_id, **data}
        return True

    def delete(self, item_id):
        return self.items.pop(item_id, None) is not None


def test_healthz_ok():
    app = create_app(repo=InMemoryRepo(healthy=True))
    client = app.test_client()
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json()["database"] == "connected"


def test_healthz_sem_conexao_retorna_503():
    app = create_app(repo=InMemoryRepo(healthy=False))
    client = app.test_client()
    resp = client.get("/healthz")
    assert resp.status_code == 503
    assert resp.get_json()["database"] == "disconnected"


def test_crud_completo_todos_os_campos():
    repo = InMemoryRepo(healthy=True)
    app = create_app(repo=repo)
    client = app.test_client()

    resp_create = client.post(
        "/novo",
        data={
            "titulo": "Relatório Pilar 3 - Banco Master",
            "categoria": "Pilar 3",
            "url_origem": "https://dadosabertos.bcb.gov.br/dataset/ir-33923798000100",
            "valor_referencia": "91200.50",
            "data_referencia": "2025-06-30",
            "status": "EM_LIQUIDACAO",
        },
        follow_redirects=True,
    )
    assert resp_create.status_code == 200
    html = resp_create.get_data(as_text=True)

    assert "Relatório Pilar 3 - Banco Master" in html
    assert "Pilar 3" in html
    assert "91200.50" in html
    assert "2025-06-30" in html
    assert "EM_LIQUIDACAO" in html
    assert "https://dadosabertos.bcb.gov.br/dataset/ir-33923798000100" in html

    resp_edit = client.post(
        "/editar/1",
        data={
            "titulo": "Balanço Auditado - Banco Master",
            "categoria": "Indicadores IF.data",
            "url_origem": "https://www.bcb.gov.br/detalhenoticia/20936/nota",
            "valor_referencia": "76100.00",
            "data_referencia": "2025-11-18",
            "status": "ARQUIVADO",
        },
        follow_redirects=True,
    )
    assert resp_edit.status_code == 200
    html_edit = resp_edit.get_data(as_text=True)
    assert "Balanço Auditado - Banco Master" in html_edit
    assert "Indicadores IF.data" in html_edit
    assert "76100.00" in html_edit
    assert "2025-11-18" in html_edit
    assert "ARQUIVADO" in html_edit

    resp_del = client.post("/excluir/1", follow_redirects=True)
    assert resp_del.status_code == 200
    assert "Balanço Auditado - Banco Master" not in resp_del.get_data(as_text=True)