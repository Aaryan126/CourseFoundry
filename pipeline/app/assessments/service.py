from uuid import UUID

from app.assessments.agent import AssessmentAgent
from app.assessments.models import (
    AssessmentContext,
    Question,
    QuestionEdit,
    QuestionProposal,
)
from app.assessments.repository import AssessmentRepository


class AssessmentValidationError(ValueError):
    pass


class AssessmentService:
    def __init__(self, repository: AssessmentRepository, agent: AssessmentAgent) -> None:
        self._repository = repository
        self._agent = agent

    async def generate_question(self, topic_id: UUID) -> Question:
        context = await self._context(topic_id)
        proposal = await self._agent.propose_question(context)
        validate_proposal(proposal, context)
        return await self._repository.replace_proposed_question(topic_id, proposal)

    async def regenerate_question(self, question_id: UUID) -> Question | None:
        existing = await self._repository.get_question(question_id)
        if existing is None:
            return None
        context = await self._context(existing.topic_id)
        proposal = await self._agent.propose_question(context, previous_question=existing.body)
        validate_proposal(proposal, context)
        return await self._repository.replace_proposed_question(existing.topic_id, proposal)

    async def list_questions_for_video(self, video_id: UUID) -> tuple[Question, ...]:
        return await self._repository.list_questions_for_video(video_id)

    async def accept_question(self, question_id: UUID) -> Question | None:
        return await self._repository.accept_question(question_id)

    async def dismiss_question(self, question_id: UUID) -> Question | None:
        return await self._repository.dismiss_question(question_id)

    async def edit_question(self, question_id: UUID, edit: QuestionEdit) -> Question | None:
        existing = await self._repository.get_question(question_id)
        if existing is None:
            return None
        context = await self._context(existing.topic_id)
        validate_edit(edit, context)
        return await self._repository.edit_question(question_id, edit)

    async def topic_is_learner_ready(self, topic_id: UUID) -> bool:
        return await self._repository.topic_has_approved_question(topic_id)

    async def _context(self, topic_id: UUID) -> AssessmentContext:
        context = await self._repository.get_context_for_topic(topic_id)
        if context is None:
            raise AssessmentValidationError("Reviewed topic context not found.")
        if not context.concepts:
            raise AssessmentValidationError("No reviewed concepts are available for assessment.")
        if not context.clips:
            raise AssessmentValidationError(
                "No usable reviewed clips are available for remediation.",
            )
        return context


def validate_edit(edit: QuestionEdit, context: AssessmentContext) -> None:
    proposal = QuestionProposal(
        body=edit.body,
        type=edit.type,
        correct_answer=edit.correct_answer,
        confidence_prompt=edit.confidence_prompt,
        remediation_rules=edit.remediation_rules,
        rationale="Instructor edit",
        confidence=1.0,
    )
    validate_proposal(proposal, context)


def validate_proposal(proposal: QuestionProposal, context: AssessmentContext) -> None:
    if not proposal.body.strip():
        raise AssessmentValidationError("Question body is required.")
    if not proposal.confidence_prompt.strip():
        raise AssessmentValidationError("Confidence prompt is required.")
    if not proposal.correct_answer:
        raise AssessmentValidationError("Correct answer is required.")
    if not proposal.remediation_rules:
        raise AssessmentValidationError("At least one remediation rule is required.")

    concept_ids = {concept.id for concept in context.concepts}
    clip_ids = {clip.id for clip in context.clips}
    for rule in proposal.remediation_rules:
        if not rule.wrong_answer_pattern.strip():
            raise AssessmentValidationError("Wrong-answer pattern is required.")
        if rule.target_clip_id is None and rule.target_concept_id is None:
            raise AssessmentValidationError("Each remediation rule needs a target.")
        if rule.target_clip_id is not None and rule.target_clip_id not in clip_ids:
            raise AssessmentValidationError("Remediation rule targets an unusable clip.")
        if rule.target_concept_id is not None and rule.target_concept_id not in concept_ids:
            raise AssessmentValidationError("Remediation rule targets an unreviewed concept.")
