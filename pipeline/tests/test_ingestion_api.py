from pathlib import Path

from fastapi.testclient import TestClient

from app.dependencies import get_ingestion_service
from app.ingestion.service import IngestionService
from app.main import app
from tests.fakes import (
    MemoryIngestionRepository,
    MemoryUploadStorage,
    NoopUrlFetcher,
    StaticASRProvider,
)


def test_upload_endpoint_processes_fixture_video_and_persists_transcript(tmp_path: Path) -> None:
    media_path = tmp_path / "lecture.mp4"
    media_path.write_bytes(b"fake media")
    service = IngestionService(
        repository=MemoryIngestionRepository(),
        asr_provider=StaticASRProvider(),
        upload_storage=MemoryUploadStorage(media_path),
        url_fetcher=NoopUrlFetcher(media_path),
    )
    app.dependency_overrides[get_ingestion_service] = lambda: service
    client = TestClient(app)

    try:
        response = client.post(
            "/videos/upload",
            files={"file": ("lecture.mp4", b"fake media", "video/mp4")},
        )

        assert response.status_code == 202
        job = response.json()
        status_response = client.get(f"/videos/jobs/{job['id']}")
        assert status_response.status_code == 200
        completed = status_response.json()
        assert completed["status"] == "complete"
        transcript_response = client.get(f"/videos/{completed['video_id']}/transcript")
        assert transcript_response.status_code == 200
        assert transcript_response.json()["text"] == "Hello adaptive learning."
    finally:
        app.dependency_overrides.clear()


def test_upload_endpoint_rejects_unsupported_file_type(tmp_path: Path) -> None:
    media_path = tmp_path / "lecture.bin"
    media_path.write_bytes(b"not media")
    service = IngestionService(
        repository=MemoryIngestionRepository(),
        asr_provider=StaticASRProvider(),
        upload_storage=MemoryUploadStorage(media_path),
        url_fetcher=NoopUrlFetcher(media_path),
    )
    app.dependency_overrides[get_ingestion_service] = lambda: service
    client = TestClient(app)

    try:
        response = client.post(
            "/videos/upload",
            files={"file": ("lecture.bin", b"not media", "application/octet-stream")},
        )

        assert response.status_code == 400
        assert "Unsupported upload content type" in response.json()["detail"]
    finally:
        app.dependency_overrides.clear()
