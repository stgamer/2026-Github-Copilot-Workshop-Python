from app import create_app


def test_get_index_returns_html():
    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.content_type


def test_post_start_returns_ok():
    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.post("/api/start")

    assert response.status_code == 200


def test_post_start_returns_json_with_duration():
    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.post("/api/start")
    body = response.get_json()

    assert "remaining_seconds" in body
    assert body["mode"] == "work"
