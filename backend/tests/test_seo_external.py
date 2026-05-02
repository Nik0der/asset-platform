from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_robots_txt_exists():
    response = client.get("/robots.txt")

    assert response.status_code == 200
    assert "User-agent" in response.text
    assert "Sitemap" in response.text


def test_sitemap_xml_exists():
    response = client.get("/sitemap.xml")

    assert response.status_code == 200
    assert "<urlset" in response.text
    assert "http://localhost:5175/" in response.text


def test_jsonld_exists():
    response = client.get("/seo/jsonld")

    assert response.status_code == 200

    data = response.json()

    assert data["@context"] == "https://schema.org"
    assert data["@type"] == "SoftwareApplication"
    assert data["name"] == "Asset Similarity"


def test_external_weather_endpoint_validation():
    response = client.get("/external/weather?latitude=200&longitude=37.6173")

    assert response.status_code == 422
