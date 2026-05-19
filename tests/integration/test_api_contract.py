from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_ingest_link_contract(monkeypatch):
    class FakeRedditService:
        def ingest(self, _url):
            from app.models.extraction import NormalizedExtraction

            return NormalizedExtraction(
                post_id="abc123",
                subreddit="IndianFood",
                title="Test Title",
                body="Test body text",
                author="user1",
                author_id="user1",
                created_at="2025-01-01T00:00:00Z",
                upvotes=10,
                downvotes=0,
                comments_count=1,
                media={"image_urls": [], "video_urls": []},
                comments=[],
                canonical_url="https://www.reddit.com/r/IndianFood/comments/abc123/test",
                platform="reddit",
            )

    monkeypatch.setattr("app.api.routes_ingest.reddit_service", FakeRedditService())
    client = TestClient(app)
    response = client.post(
        "/api/ingest/link",
        json={"reddit_url": "https://www.reddit.com/r/IndianFood/comments/abc123/test"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["post_id"] == "reddit_abc123"
    assert payload["source"]["platform"] == "reddit"


def test_ingest_image_contract(monkeypatch, tmp_path):
    class FakeMediaService:
        def ingest_image(self, _path):
            from app.models.extraction import NormalizedExtraction

            return NormalizedExtraction(
                post_id="img001",
                title="Image extraction",
                body="Visible text from image",
                media={"image_urls": ["sample.jpg"], "video_urls": []},
                comments=[],
                canonical_url="https://www.reddit.com",
                platform="reddit",
            )

    monkeypatch.setattr("app.api.routes_ingest.media_service", FakeMediaService())
    client = TestClient(app)
    response = client.post(
        "/api/ingest/image",
        files={"file": ("sample.jpg", b"fake-image-bytes", "image/jpeg")},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["source"]["platform"] == "reddit"
    assert isinstance(payload["media"]["image_urls"], list)


def test_job_lookup_not_found():
    client = TestClient(app)
    response = client.get("/api/jobs/not-a-real-job")
    assert response.status_code == 404

