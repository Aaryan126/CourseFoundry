from pathlib import Path
from uuid import UUID, uuid4

from fastapi import UploadFile

from app.asr.base import ASRProvider, Transcript, TranscriptWord
from app.ingestion.models import (
    IngestionJob,
    IngestionJobStatus,
    SourceKind,
    StoredUpload,
    transcript_to_json,
)
from app.ingestion.repository import IngestionRepository


class StaticASRProvider(ASRProvider):
    async def transcribe(self, media_path: Path) -> Transcript:
        return Transcript(
            text="Hello adaptive learning.",
            words=(
                TranscriptWord(text="Hello", start_seconds=0.0, end_seconds=0.4),
                TranscriptWord(text="adaptive", start_seconds=0.5, end_seconds=1.0),
                TranscriptWord(text="learning.", start_seconds=1.1, end_seconds=1.7),
            ),
        )


class MemoryIngestionRepository(IngestionRepository):
    def __init__(self) -> None:
        self.jobs: dict[UUID, IngestionJob] = {}
        self.transcripts: dict[UUID, dict[str, object]] = {}

    async def create_video_and_job(
        self,
        source_kind: SourceKind,
        source_uri: str,
        course_id: UUID | None,
        content_type: str | None,
    ) -> IngestionJob:
        del content_type
        video_id = uuid4()
        job = IngestionJob(
            id=uuid4(),
            video_id=video_id,
            course_id=course_id,
            source_kind=source_kind,
            source_uri=source_uri,
            status=IngestionJobStatus.QUEUED,
            progress=0,
            error_message=None,
        )
        self.jobs[job.id] = job
        return job

    async def mark_processing(self, job_id: UUID) -> None:
        job = self.jobs[job_id]
        self.jobs[job_id] = _replace_job(
            job,
            status=IngestionJobStatus.PROCESSING,
            progress=10,
            error_message=None,
        )

    async def mark_complete(self, job_id: UUID, transcript: Transcript) -> None:
        job = self.jobs[job_id]
        if job.video_id is not None:
            self.transcripts[job.video_id] = transcript_to_json(transcript)
        self.jobs[job_id] = _replace_job(
            job,
            status=IngestionJobStatus.COMPLETE,
            progress=100,
            error_message=None,
        )

    async def mark_failed(self, job_id: UUID, error_message: str) -> None:
        job = self.jobs[job_id]
        self.jobs[job_id] = _replace_job(
            job,
            status=IngestionJobStatus.FAILED,
            progress=100,
            error_message=error_message,
        )

    async def get_job(self, job_id: UUID) -> IngestionJob | None:
        return self.jobs.get(job_id)

    async def get_video_transcript(self, video_id: UUID) -> dict[str, object] | None:
        return self.transcripts.get(video_id)


class MemoryUploadStorage:
    def __init__(self, path: Path, content_type: str = "video/mp4") -> None:
        self._path = path
        self._content_type = content_type

    async def store(self, upload: UploadFile) -> StoredUpload:
        if upload.content_type == "application/octet-stream":
            raise ValueError("Unsupported upload content type: application/octet-stream")
        return StoredUpload(
            path=self._path,
            source_uri=str(self._path),
            content_type=upload.content_type or self._content_type,
        )


class NoopUrlFetcher:
    def __init__(self, path: Path) -> None:
        self._path = path

    async def fetch(self, url: str) -> Path:
        if "unsupported" in url:
            raise ValueError("URL did not resolve to a supported direct audio/video file.")
        return self._path


def _replace_job(
    job: IngestionJob,
    status: IngestionJobStatus,
    progress: float,
    error_message: str | None,
) -> IngestionJob:
    return IngestionJob(
        id=job.id,
        video_id=job.video_id,
        course_id=job.course_id,
        source_kind=job.source_kind,
        source_uri=job.source_uri,
        status=status,
        progress=progress,
        error_message=error_message,
    )
