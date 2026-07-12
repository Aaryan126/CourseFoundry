from uuid import UUID

from app.graph.agent import ConceptGraphAgent
from app.graph.models import (
    Concept,
    ConceptEdit,
    ConceptGraph,
    ConceptGraphEdge,
    EdgeEdit,
    GraphReviewStatus,
)
from app.graph.review_repository import ConceptGraphRepository
from app.graph.validator import GraphValidationError, validate_no_cycle


class ConceptGraphValidationError(ValueError):
    pass


class ConceptGraphService:
    def __init__(self, repository: ConceptGraphRepository, agent: ConceptGraphAgent) -> None:
        self._repository = repository
        self._agent = agent

    async def propose_graph(self, course_id: UUID) -> ConceptGraph:
        context = await self._repository.get_course_context(course_id)
        if context is None:
            raise ConceptGraphValidationError("No accepted or edited topics found for this course.")
        proposal = await self._agent.propose_graph(context)
        return await self._repository.replace_ai_graph(course_id, proposal)

    async def get_graph(self, course_id: UUID) -> ConceptGraph:
        return await self._repository.get_graph(course_id)

    async def edit_concept(self, concept_id: UUID, edit: ConceptEdit) -> Concept | None:
        _validate_concept_edit(edit)
        return await self._repository.edit_concept(concept_id, edit)

    async def accept_concept(self, concept_id: UUID) -> Concept | None:
        return await self._repository.accept_concept(concept_id)

    async def dismiss_concept(self, concept_id: UUID) -> Concept | None:
        return await self._repository.dismiss_concept(concept_id)

    async def merge_concepts(
        self,
        source_concept_id: UUID,
        target_concept_id: UUID,
    ) -> Concept | None:
        return await self._repository.merge_concepts(source_concept_id, target_concept_id)

    async def add_edge(self, course_id: UUID, edit: EdgeEdit) -> ConceptGraphEdge:
        _validate_edge_edit(edit)
        return await self._repository.add_edge(course_id, edit)

    async def edit_edge(self, edge_id: UUID, edit: EdgeEdit) -> ConceptGraphEdge | None:
        _validate_edge_edit(edit)
        return await self._repository.edit_edge(edge_id, edit)

    async def accept_edge(self, edge_id: UUID) -> ConceptGraphEdge | None:
        return await self._repository.accept_edge(edge_id)

    async def dismiss_edge(self, edge_id: UUID) -> ConceptGraphEdge | None:
        return await self._repository.dismiss_edge(edge_id)


def graph_warnings(graph: ConceptGraph) -> list[str]:
    active_concepts = {
        concept.id
        for concept in graph.concepts
        if concept.review_status != GraphReviewStatus.DISMISSED
        and concept.merged_into_concept_id is None
    }
    active_edges = {
        (edge.from_concept_id, edge.to_concept_id)
        for edge in graph.edges
        if edge.review_status != GraphReviewStatus.DISMISSED
        and edge.from_concept_id in active_concepts
        and edge.to_concept_id in active_concepts
    }
    warnings: list[str] = []
    try:
        validate_no_cycle(active_edges)
    except GraphValidationError as exc:
        warnings.append(str(exc))

    connected = {concept_id for edge in active_edges for concept_id in edge}
    isolated = [
        concept.name
        for concept in graph.concepts
        if concept.id in active_concepts and concept.id not in connected
    ]
    if isolated:
        warnings.append(
            "Active concepts with no prerequisite path: " + ", ".join(sorted(isolated))
        )

    dismissed_edges = [
        edge
        for edge in graph.edges
        if edge.review_status == GraphReviewStatus.DISMISSED
        and (edge.from_concept_id in active_concepts or edge.to_concept_id in active_concepts)
    ]
    if dismissed_edges:
        warnings.append(
            f"{len(dismissed_edges)} dismissed edge(s) remain visible for traceability."
        )
    return warnings


def _validate_concept_edit(edit: ConceptEdit) -> None:
    if not edit.name.strip():
        raise ConceptGraphValidationError("Concept name is required.")


def _validate_edge_edit(edit: EdgeEdit) -> None:
    if edit.from_concept_id == edit.to_concept_id:
        raise ConceptGraphValidationError("Concept edge cannot point to itself.")
