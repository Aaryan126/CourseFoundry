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
from app.segmentation.agent import SegmentationAgent
from app.segmentation.models import (
    Topic,
    TopicEdit,
    TopicProposal,
    TopicReviewStatus,
    VideoTranscript,
)
from app.segmentation.models import (
    TranscriptWord as SegmentationTranscriptWord,
)
from app.segmentation.repository import TopicRepository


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


class StaticSegmentationAgent(SegmentationAgent):
    def __init__(self, proposals: tuple[TopicProposal, ...]) -> None:
        self._proposals = proposals

    async def propose_topics(self, transcript: VideoTranscript) -> tuple[TopicProposal, ...]:
        del transcript
        return self._proposals


class MemoryTopicRepository(TopicRepository):
    def __init__(self, transcript: VideoTranscript | None = None) -> None:
        self.transcript = transcript or VideoTranscript(
            video_id=uuid4(),
            course_id=uuid4(),
            text="",
            words=(),
        )
        self.topics: dict[UUID, Topic] = {}

    async def get_video_transcript(self, video_id: UUID) -> VideoTranscript | None:
        if video_id != self.transcript.video_id:
            return None
        return self.transcript

    async def replace_ai_proposals(
        self,
        video_id: UUID,
        course_id: UUID,
        proposals: tuple[TopicProposal, ...],
    ) -> tuple[Topic, ...]:
        self.topics = {
            topic_id: topic
            for topic_id, topic in self.topics.items()
            if not (
                topic.video_id == video_id
                and topic.review_status == TopicReviewStatus.PROPOSED
            )
        }
        created = tuple(
            self._topic_from_proposal(video_id, course_id, proposal) for proposal in proposals
        )
        for topic in created:
            self.topics[topic.id] = topic
        return created

    async def list_topics(self, video_id: UUID) -> tuple[Topic, ...]:
        return tuple(
            sorted(
                (
                    topic
                    for topic in self.topics.values()
                    if topic.video_id == video_id
                    and topic.review_status != TopicReviewStatus.DISMISSED
                ),
                key=lambda topic: topic.start_seconds,
            )
        )

    async def get_topic(self, topic_id: UUID) -> Topic | None:
        return self.topics.get(topic_id)

    async def edit_topic(self, topic_id: UUID, edit: TopicEdit) -> Topic | None:
        topic = self.topics.get(topic_id)
        if topic is None:
            return None
        updated = _replace_topic(
            topic,
            title=edit.title,
            summary=edit.summary,
            start_seconds=edit.start_seconds,
            end_seconds=edit.end_seconds,
            review_status=TopicReviewStatus.EDITED,
            instructor_revision=_edit_json(edit),
            approved_at="now",
            dismissed_at=None,
        )
        self.topics[topic_id] = updated
        return updated

    async def accept_topic(self, topic_id: UUID) -> Topic | None:
        topic = self.topics.get(topic_id)
        if topic is None:
            return None
        updated = _replace_topic(
            topic,
            review_status=TopicReviewStatus.ACCEPTED,
            approved_at="now",
            dismissed_at=None,
        )
        self.topics[topic_id] = updated
        return updated

    async def dismiss_topic(self, topic_id: UUID) -> Topic | None:
        topic = self.topics.get(topic_id)
        if topic is None:
            return None
        updated = _replace_topic(
            topic,
            review_status=TopicReviewStatus.DISMISSED,
            dismissed_at="now",
        )
        self.topics[topic_id] = updated
        return updated

    async def add_manual_topic(
        self,
        video_id: UUID,
        course_id: UUID,
        edit: TopicEdit,
    ) -> Topic:
        topic = Topic(
            id=uuid4(),
            course_id=course_id,
            video_id=video_id,
            title=edit.title,
            summary=edit.summary,
            start_seconds=edit.start_seconds,
            end_seconds=edit.end_seconds,
            review_status=TopicReviewStatus.EDITED,
            ai_proposal=None,
            instructor_revision=_edit_json(edit),
            approved_at="now",
            dismissed_at=None,
        )
        self.topics[topic.id] = topic
        return topic

    def _topic_from_proposal(
        self,
        video_id: UUID,
        course_id: UUID,
        proposal: TopicProposal,
    ) -> Topic:
        return Topic(
            id=uuid4(),
            course_id=course_id,
            video_id=video_id,
            title=proposal.title,
            summary=proposal.summary,
            start_seconds=proposal.start_seconds,
            end_seconds=proposal.end_seconds,
            review_status=TopicReviewStatus.PROPOSED,
            ai_proposal={
                "title": proposal.title,
                "summary": proposal.summary,
                "start_seconds": proposal.start_seconds,
                "end_seconds": proposal.end_seconds,
                "evidence": proposal.evidence,
                "confidence": proposal.confidence,
            },
            instructor_revision=None,
            approved_at=None,
            dismissed_at=None,
        )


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


def _replace_topic(
    topic: Topic,
    *,
    title: str | None = None,
    summary: str | None = None,
    start_seconds: float | None = None,
    end_seconds: float | None = None,
    review_status: TopicReviewStatus | None = None,
    instructor_revision: dict[str, object] | None = None,
    approved_at: str | None = None,
    dismissed_at: str | None = None,
) -> Topic:
    return Topic(
        id=topic.id,
        course_id=topic.course_id,
        video_id=topic.video_id,
        title=topic.title if title is None else title,
        summary=topic.summary if summary is None else summary,
        start_seconds=topic.start_seconds if start_seconds is None else start_seconds,
        end_seconds=topic.end_seconds if end_seconds is None else end_seconds,
        review_status=topic.review_status if review_status is None else review_status,
        ai_proposal=topic.ai_proposal,
        instructor_revision=(
            topic.instructor_revision if instructor_revision is None else instructor_revision
        ),
        approved_at=topic.approved_at if approved_at is None else approved_at,
        dismissed_at=topic.dismissed_at if dismissed_at is None else dismissed_at,
    )


def _edit_json(edit: TopicEdit) -> dict[str, object]:
    return {
        "title": edit.title,
        "summary": edit.summary,
        "start_seconds": edit.start_seconds,
        "end_seconds": edit.end_seconds,
        "action": edit.action,
    }


def segmentation_words(duration_minutes: int = 36) -> tuple[SegmentationTranscriptWord, ...]:
    words: list[SegmentationTranscriptWord] = []
    for minute in range(duration_minutes):
        prefix = "Now" if minute in {0, 12, 24} else "detail"
        for index, text in enumerate([prefix, "linear", "algebra", "concepts"]):
            start = minute * 60 + index
            words.append(
                SegmentationTranscriptWord(
                    text=text,
                    start_seconds=float(start),
                    end_seconds=float(start + 0.5),
                )
            )
    return tuple(words)
