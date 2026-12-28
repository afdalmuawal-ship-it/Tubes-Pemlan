from datetime import date, timedelta
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
import data_access, resilience_engine as r
from ai_evaluator import EvaluationService, IAIEvaluator, MockAIEvaluator
from presentation.routes import app

client = TestClient(app)
DATA = {"nama_pemesan": "Andi", "lapangan_id": "LPG-001",
        "tanggal": str(date.today() + timedelta(days=30)), "jam_mulai": "08:00", "jam_selesai": "09:00"}

def test_crud_dan_aturan_bisnis():
    hasil = client.post("/booking", json=DATA)
    assert hasil.status_code == 201
    url = "/booking/" + hasil.json()["id"]
    assert client.post("/booking", json=DATA).status_code == 409
    assert client.get(url).status_code == 200
    ubah = {k: v for k, v in DATA.items() if k != "nama_pemesan"}
    assert client.put(url, json=ubah).status_code == 200
    client.post(url + "/batalkan")
    assert client.post(url + "/bayar").status_code == 409
    assert client.delete(url).status_code == 200
    assert client.get(url).status_code == 404

def test_validasi_dan_audit():
    assert client.post("/booking", json={**DATA, "nama_pemesan": "An"}).status_code == 422
    assert client.get("/audit").json()["total_request"] > 0

def test_foreign_key():
    with pytest.raises(IntegrityError):
        data_access.tambah_feedback({"id": "f1", "booking_id": "tidak-ada", "teks_feedback": "halo"})

def test_evaluator():
    assert EvaluationService(MockAIEvaluator()).nilai("lapangan kotor").grade == "B"
    class Rusak(IAIEvaluator):
        def evaluate(self, teks): return {"grade": "Z", "similarity_score": 2, "notes": ""}
    with pytest.raises(ValidationError):
        EvaluationService(Rusak()).nilai("x")

@pytest.mark.parametrize("acak,sumber", [([1], "utama"), ([0, 0, 1], "utama"), ([0, 0, 0, 0], "cadangan")])
def test_retry_dan_fallback(monkeypatch, acak, sumber):
    nilai = iter(acak)
    monkeypatch.setattr(r.random, "random", lambda: next(nilai))
    monkeypatch.setattr(r.time, "sleep", lambda _: None)
    hasil = r.ResilientFeedbackService(r.FlakyAICore(0.5)).execute("bagus")
    assert hasil.sumber == sumber
