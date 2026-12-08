from app import app


def client():
    return app.test_client()


def test_sante():
    r = client().get("/sante")
    assert r.status_code == 200 and r.get_json() == {"statut": "ok"}


def test_accueil_compte_les_visites():
    c = client()
    premiere = c.get("/").get_json()["visites"]
    assert c.get("/").get_json()["visites"] == premiere + 1


def test_message_configurable(monkeypatch):
    monkeypatch.setenv("MESSAGE", "test")
    assert client().get("/").get_json()["message"] == "test"
