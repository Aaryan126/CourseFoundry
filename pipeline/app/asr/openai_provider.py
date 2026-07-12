from pathlib import Path

from app.asr.base import ASRProvider, Transcript


class OpenAIASRProvider(ASRProvider):
    """OpenAI-backed ASR adapter.

    The OpenAI client integration will be added in Phase 1. Until then this
    adapter exists to keep pipeline code pinned to the internal ASRProvider
    contract rather than a vendor payload shape.
    """

    def __init__(self, api_key: str | None) -> None:
        self._api_key = api_key

    async def transcribe(self, media_path: Path) -> Transcript:
        raise NotImplementedError("OpenAI ASR integration is scheduled for Phase 1.")
