from pathlib import Path

from openai import AsyncOpenAI

from app.asr.base import ASRProvider, Transcript, TranscriptWord


class OpenAIASRProvider(ASRProvider):
    """OpenAI-backed ASR adapter that returns only internal transcript models."""

    def __init__(self, api_key: str | None, model: str = "whisper-1") -> None:
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    async def transcribe(self, media_path: Path) -> Transcript:
        with media_path.open("rb") as audio_file:
            response = await self._client.audio.transcriptions.create(
                file=audio_file,
                model=self._model,
                response_format="verbose_json",
                timestamp_granularities=["word"],
            )

        raw_words = response.words or []
        words = tuple(
            TranscriptWord(
                text=str(word.word),
                start_seconds=float(word.start),
                end_seconds=float(word.end),
            )
            for word in raw_words
        )
        return Transcript(text=str(response.text), words=words)
