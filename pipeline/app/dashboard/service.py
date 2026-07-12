from uuid import UUID

from app.dashboard.models import (
    DashboardAction,
    DashboardSignal,
    DashboardSignalStatus,
    DashboardSummary,
    LearnerOverride,
)
from app.dashboard.repository import DashboardRepository
from app.dashboard.signal_generation import generate_signal_proposals


class DashboardValidationError(ValueError):
    pass


class DashboardService:
    def __init__(self, repository: DashboardRepository) -> None:
        self._repository = repository

    async def refresh_dashboard(self, course_id: UUID) -> DashboardSummary:
        learner_count = await self._repository.learner_count(course_id)
        attempt_count = await self._repository.attempt_count(course_id)
        if learner_count > 0 or attempt_count > 0:
            proposals = generate_signal_proposals(
                concept_stats=await self._repository.concept_stats(course_id),
                question_stats=await self._repository.question_stats(course_id),
                clip_stats=await self._repository.clip_stats(course_id),
            )
            for proposal in proposals:
                await self._repository.upsert_signal(course_id, proposal)
        signals = await self._repository.open_signals(course_id)
        return DashboardSummary(
            course_id=course_id,
            learner_count=learner_count,
            attempt_count=attempt_count,
            signals=signals,
        )

    async def accept_signal(
        self,
        signal_id: UUID,
        action: DashboardAction,
    ) -> DashboardSignal | None:
        return await self._repository.accept_signal(signal_id, action)

    async def edit_signal(
        self,
        signal_id: UUID,
        action: DashboardAction,
    ) -> DashboardSignal | None:
        return await self._repository.edit_signal(signal_id, action)

    async def dismiss_signal(
        self,
        signal_id: UUID,
        action: DashboardAction,
    ) -> DashboardSignal | None:
        return await self._repository.dismiss_signal(signal_id, action)

    async def apply_learner_override(self, override: LearnerOverride) -> None:
        if override.action not in {"skip_ahead", "send_back"}:
            raise DashboardValidationError(
                "Learner override action must be skip_ahead or send_back.",
            )
        await self._repository.apply_learner_override(override)


def not_enough_data(summary: DashboardSummary) -> bool:
    return summary.learner_count == 0 and summary.attempt_count == 0 and not summary.signals


def action_result_label(status: DashboardSignalStatus, retroactive: bool) -> str:
    scope = (
        "retroactively reprocessed in-progress learners"
        if retroactive
        else "applies going forward"
    )
    return f"{status.value}; {scope}"
