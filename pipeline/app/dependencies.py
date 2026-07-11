from functools import lru_cache

from app.asr.factory import build_asr_provider
from app.config import Settings, get_settings
from app.ingestion.postgres_repository import PostgresIngestionRepository
from app.ingestion.service import IngestionService
from app.ingestion.storage import LocalUploadStorage
from app.ingestion.url_fetcher import DirectUrlFetcher
from app.segmentation.factory import build_segmentation_agent
from app.segmentation.postgres_repository import PostgresTopicRepository
from app.segmentation.service import SegmentationService


@lru_cache
def get_ingestion_service() -> IngestionService:
    settings = get_settings()
    return build_ingestion_service(settings)


def build_ingestion_service(settings: Settings) -> IngestionService:
    return IngestionService(
        repository=PostgresIngestionRepository(settings.database_url),
        asr_provider=build_asr_provider(settings),
        upload_storage=LocalUploadStorage(settings.local_video_storage_path),
        url_fetcher=DirectUrlFetcher(
            settings.local_video_storage_path,
            settings.direct_url_download_timeout_seconds,
        ),
    )


@lru_cache
def get_segmentation_service() -> SegmentationService:
    settings = get_settings()
    return build_segmentation_service(settings)


def build_segmentation_service(settings: Settings) -> SegmentationService:
    return SegmentationService(
        repository=PostgresTopicRepository(settings.database_url),
        agent=build_segmentation_agent(settings),
    )
