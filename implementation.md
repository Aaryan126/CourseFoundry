# Implementation Status

**Purpose of this document:** This is the single source of truth for "what actually exists right now" in this project. It is a *live* document — it must be updated every time meaningful progress is made (a phase completes, a stack decision is made or changed, a scope decision diverges from `plan.md`/`prd.md`). Any coding agent picking up work on this project should read this file first, before `plan.md` or `prd.md`, to understand current state. See `AGENTS.md` for the exact update rules.

---

## Current Phase

**Active phase:** Paused before Phase 10 — Polish, Performance, Accessibility Hardening
**Status:** Phase 10 not started
**Last updated:** 2026-07-12

---

## Phase Completion Tracker

| Phase | Status | Automated tests passing | Human tests confirmed by user | Notes |
|---|---|---|---|---|
| 0 — Scaffolding & architecture decisions | Complete | Yes | Yes | User confirmed Phase 0 human checklist passed on 2026-07-11. |
| 1 — Video ingestion & transcription | Complete | Yes | Yes | User confirmed Phase 1 human checklist passed on 2026-07-11. |
| 2 — Segmentation + editable outline | Complete | Yes | Yes | User confirmed Phase 2 human checklist; coverage-gap UX blocker fixed before completion. |
| 3 — Concept graph + graph editor | Complete | Yes | Yes | User confirmed Phase 3 human checklist passed on 2026-07-12; graph structure held up reasonably well, edit interactions were usable, and full graph view stayed usable in current test scale. |
| 4 — Clip extraction & tagging | Complete | Yes | Yes | User confirmed Phase 4 human checklist passed on 2026-07-12; preview player worked for spot checks, sampled clips met the no-mid-sentence quality bar, and flag/re-cut flow worked as expected. |
| 5 — Assessment generation + approval UI | Complete | Yes | Yes | User confirmed Phase 5 human checklist passed on 2026-07-12; generated questions across several real topics met the tracked ~90%+ light-edit quality target, regenerate variants were meaningfully different/correct, and unapproved-question learner gate was verified as hard-blocking. |
| 6 — Adaptive learning path engine | Complete | Yes | Yes | User confirmed Phase 6 human checklist passed on 2026-07-12; learner role-play routing felt sensible/transparent and confidence-threshold policy changes visibly affected routing behavior. |
| 7 — Learner experience (player) | Complete | Yes | Yes | User confirmed Phase 7 human checklist passed on 2026-07-12; desktop and mobile learner run-through had no confusing/slow/opaque moments worth flagging, and remediation felt like targeted support rather than punishment. |
| 8 — Instructor dashboard | Complete | Yes | Yes | User confirmed Phase 8 human checklist passed on 2026-07-12; dashboard signals were actionable, correction loop worked end to end, and manual per-learner override worked. |
| 9 — Feedback loop hardening & traceability | Complete | Yes | Yes | User confirmed Phase 9 human checklist passed on 2026-07-12; AI rationale is traceable in the UI and dashboard action scope is clear at a glance. |
| 10 — Polish, performance, accessibility | Not started | — | — | Remaining work; intentionally not started because project is paused after Phase 9. |

Status values to use: `Not started`, `In progress`, `Automated tests passing / awaiting human confirmation`, `Complete`.

---

## Confirmed Architecture Decisions

*(Record finalized architecture choices here with a one-line rationale and date. This section is the record `AGENTS.md` uses to keep `prd.md` Section 8 in sync if the real stack diverges from the recommendation.)*

- 2026-07-11: LLM provider/model is OpenAI GPT-5.4 for all LLM-powered agents (segmentation, concept-graph building, clip extraction/classification, assessment generation, and dashboard diagnosis) so the project uses one consistent reasoning model across the AI pipeline.
- 2026-07-11: Graph storage is Postgres adjacency tables with DAG validation and recursive CTE traversal, behind a graph repository/service boundary so a future move to a dedicated graph DB is not invasive.
- 2026-07-11: ASR starts with OpenAI transcription behind a strict provider abstraction so pipeline code does not depend directly on one vendor's API shape.
- 2026-07-11: Video delivery is Mux for production, with a local storage/HLS-compatible shim for development and CI so tests and Docker Compose do not require external credentials.

---

## Scope Decisions & Deviations from `prd.md` / `plan.md`

*(Log anything where the actual build diverges from what those documents currently say — e.g. a phase gets split, a feature gets deferred, priorities change. Each entry should note what changed, why, and whether `prd.md`/`plan.md` have been updated to match — per `AGENTS.md`, they should be.)*

- 2026-07-11: Changed the recommended LLM stack to OpenAI GPT-5.4 at user request. Updated `prd.md` Section 8 and `plan.md` agent deliverables to match.
- 2026-07-11: Process clarification from user: future architecture decisions must be proposed and approved before being logged as confirmed in `implementation.md`; no doc changes needed because this clarifies how `AGENTS.md` should be applied.
- 2026-07-11: User initialized git and made the initial commit. Standing practice added to `AGENTS.md`: commit at meaningful checkpoints, at end of each phase at minimum.
- 2026-07-11: Phase 3 graph review decisions: concepts and edges both use proposed/accepted/edited/dismissed review states; merge duplicate concepts is in scope for Phase 3; dismissed concepts and edges remain visible in the graph editor with muted styling for traceability.

---

## Known Issues / Open Risks

*(Carry forward anything from `prd.md` Section 12 that becomes concretely relevant, plus anything newly discovered during build.)*

- 2026-07-11: `npm audit --audit-level=moderate` reports a moderate PostCSS advisory through the current Next.js dependency tree. Actual exposure: PostCSS is used by Next's build/CSS processing path and is not shipped as learner-facing browser code, so risk is primarily build-time unless untrusted CSS is processed; `npm audit fix --force` would install a breaking/downgraded Next version, so no automated fix was applied.
- 2026-07-11: ASR occasionally produces intro/noise artifacts in transcript output, observed as repeated "GERRARD STREET" text at the start of a real lecture transcript. Tolerated for now; revisit if it affects segmentation quality in Phase 2 or becomes frequent across more source videos.
- 2026-07-11: Human Phase 2 testing found a segmentation endpoint 500 because Postgres `numeric` topic time columns are returned as Python `Decimal` values and the row parser rejected them. Fixed the parser to accept `Decimal` and added regression coverage; keep watching this path during the next human checklist retry.
- 2026-07-11: Phase 2 human retry showed edit controls persist as designed, including accepted, edited, split, and dismissed states. Dismiss intentionally removes a topic from the active outline while preserving its database row; watch in later phases that downstream processing clearly excludes dismissed topics and does not treat active outline gaps as accidental data loss.
- 2026-07-11: User identified silent dismiss-created active outline gaps as a Phase 2 UX blocker. Fixed by adding visible active-outline coverage warnings and regression coverage before marking Phase 2 Complete.
- 2026-07-11: Human Phase 3 testing found `Generate Graph` appeared to do nothing when all topics were still proposed. Backend correctly blocked graph generation because Phase 3 must consume reviewed topics; fixed the UI to disable graph generation and show a visible reviewed-topic prerequisite warning until at least one topic is accepted or edited.
- 2026-07-11: Human Phase 3 testing confirmed accept actions persist, but reviewed topics/concepts still looked actionable because the accept button remained visually unchanged. Fixed by showing completed disabled button states (`Accepted`, `Edited`, `Dismissed`) for reviewed topics, concepts, and edges.
- 2026-07-12: Phase 3 human test found the generated prerequisite structure reasonably matched the real lecture and edit interactions were usable. No specific blocking wrong/missing edges were reported; continue logging concrete edge-quality misses as more lecture types are tested.
- 2026-07-12: Phase 3 full-graph view stayed usable at the current tested scale, but the `prd.md` Section 12 focus-view risk remains open for larger courses with dense graphs.
- 2026-07-12: Phase 4 human testing found clip generation returned 400 for an accepted topic with no reviewed concept tags. Backend behavior is correct because clips must be concept-tagged from the reviewed graph; fixed the UI to block/explain this prerequisite per topic and show reviewed linked concept counts.
- 2026-07-12: Phase 4 human testing found generated clip proposals can become overlapping after sentence/word boundary snapping, producing `Generated clips overlap too much`. Fixed by normalizing adjacent snapped boundaries to the previous clean end boundary and adding regression coverage.
- 2026-07-12: Phase 4 spot-check quality note: boundary quality is now guarded by word-timestamp snapping and overlap normalization, but human review still needs to confirm the >95% no mid-sentence/mid-thought target on real videos. The inline preview addendum is being added specifically to make that quality check practical.
- 2026-07-12: Phase 4 human test confirmed sampled generated clips held up against the >95% no-mid-sentence/no-mid-thought cut quality bar using the inline preview player. No specific bad cuts were reported during sign-off; continue logging concrete boundary misses as more real videos are tested.
- 2026-07-12: Phase 5 human test quality metric: generated questions across several real topics needed only light edits roughly ~90%+ of the time, meeting the `prd.md` Section 10 tracked quality target for assessment generation. Continue tracking this rate across more courses rather than treating it as a one-off pass/fail.
- 2026-07-12: Phase 6 stuck-loop dashboard signals are persisted in the existing `dashboard_signals` table with `status = 'open'` and are not silently dropped. They do not have an instructor-facing dashboard UI until Phase 8, but the data is stored now and Phase 8 must surface those existing open signals.

---

## What Exists Right Now (functional inventory)

*(This is the part a coding agent will read most often — keep it concrete and accurate. Update immediately when something is built, not at the end of a session.)*

### Repo structure
- Monorepo scaffold exists with root npm workspace config.
- `/web` contains a minimal Next.js app with an API health route and Vitest test.
- `/pipeline` contains a FastAPI service scaffold, provider abstractions, graph repository boundary, SQL migration, and Pytest tests.
- `/shared` contains shared TypeScript/Zod schemas used by the web health route.
- `.github/workflows/ci.yml` defines separate web/shared and pipeline CI jobs.
- `docker-compose.yml` defines Postgres, pipeline, and web services with health checks.

### Backend / pipeline services
- FastAPI app exists at `/pipeline/app/main.py`.
- Health endpoint exists at `GET /health`.
- Phase 1 ingestion endpoints exist:
  - `POST /videos/upload` accepts an uploaded audio/video file and queues transcription.
  - `POST /videos/url` accepts a direct audio/video URL and queues transcription.
  - `GET /videos/jobs/{job_id}` returns queued/processing/complete/failed status.
  - `GET /videos/{video_id}/transcript` returns persisted transcript JSON once available.
- ASR provider boundary exists (`ASRProvider`) with an OpenAI adapter implementation that maps OpenAI verbose JSON word timestamps into the internal `Transcript` model.
- Video delivery provider boundary exists (`VideoDeliveryProvider`) with local dev adapter and Mux production adapter stub scheduled for Phase 1 implementation.
- Graph repository boundary exists with a Postgres implementation using DAG cycle detection and an eligible-next-concepts query.
- Ingestion job service exists with persisted job states and background processing.
- Direct media URLs are downloaded through the URL fetcher; YouTube URLs are handled through a `yt-dlp` fallback.
- Pipeline container applies SQL migrations at startup before launching FastAPI.
- 2026-07-11: Fixed browser ingestion failures found during human testing: pipeline now enables CORS for the local web origin, and Postgres JSONB writes use psycopg `Jsonb` adapters for video metadata and transcripts.
- 2026-07-11: Fixed large lecture transcription failure found during human testing. OpenAI ASR adapter now uses ffmpeg to extract mono 16 kHz MP3 audio at 32 kbps, splits oversized audio below the transcription payload limit, transcribes chunks, and merges word timestamps with offsets.
- Phase 2 segmentation backend now exists:
  - `SegmentationAgent` abstraction exists with an OpenAI GPT-5.4 adapter for production and a deterministic local heuristic adapter for tests/local fallback.
  - Segmentation prompt explicitly instructs the model to ignore obvious ASR intro/noise artifacts such as repeated venue names unless pedagogically meaningful.
  - Topic service validates proposed ranges for positive duration, overlaps, and large gaps before persisting.
  - Topic review endpoints exist:
    - `POST /videos/{video_id}/segment` proposes and persists AI topics for a completed transcript.
    - `GET /videos/{video_id}/topics` lists active topics.
    - `POST /videos/{video_id}/topics` adds an instructor-authored topic.
    - `PATCH /videos/topics/{topic_id}` saves a manual instructor edit.
    - `POST /videos/topics/{topic_id}/accept` marks a topic accepted.
    - `POST /videos/topics/{topic_id}/dismiss` dismisses a topic without deleting its trace.
    - `POST /videos/topics/merge` merges adjacent topics as an instructor revision.
    - `POST /videos/topics/{topic_id}/split` splits a topic into two instructor revisions.
- Phase 3 graph backend is in progress:
  - `ConceptGraphAgent` abstraction exists with OpenAI GPT-5.4 and deterministic local providers.
  - Graph generation uses accepted/edited topics as input and produces proposed concepts plus proposed prerequisite edges.
  - Concept and edge review endpoints exist for generate, list, accept, edit, dismiss, merge duplicate concepts, and add/edit/dismiss/accept edges.
  - Pure Python DAG validator exists for unit tests and service-level checks.
  - Postgres graph review repository enforces DAG validation with a recursive CTE before inserting/updating active edges.
  - Dismissing a concept keeps it visible and auto-dismisses incident edges so orphaning is explicit.
  - Merging duplicate concepts marks the source concept dismissed, records `merged_into_concept_id`, and relinks/dismisses affected edges as needed.
  - Graph responses include warning strings for isolated active concepts, cycles, and dismissed edges retained for traceability.
- Phase 4 clip extraction backend is in progress:
  - `ClipExtractionAgent` abstraction exists with OpenAI GPT-5.4 and deterministic local providers.
  - Clip boundary snapping uses word-level transcript timestamps and sentence-ending heuristics before persistence.
  - Clip service validates no mid-word boundaries, required concept tags, topic-contained ranges, and excessive gaps/overlaps.
  - Clip service normalizes adjacent overlaps introduced by boundary snapping before coverage validation.
  - Clip API endpoints exist for generating clips for a reviewed topic, listing video clips, flagging a clip with instructor notes, and re-cutting a flagged clip with notes.
  - Clip persistence stores source-video time references in `clips`, concept tags in `clip_concepts`, and flag/re-cut traceability via clip status and supersession fields.
- Phase 5 assessment backend now exists:
  - `AssessmentAgent` abstraction exists with OpenAI GPT-5.4 and deterministic local providers.
  - Assessment generation consumes only reviewed topics, accepted/edited concepts linked to the topic, and active/flagged non-superseded clips.
  - Assessment service validates remediation targets against usable reviewed clips and reviewed concepts before persistence.
  - Question review endpoints exist for generate, list by video, accept, edit, dismiss, regenerate, and learner-gate checks.
  - Learner gate endpoint hard-blocks topic visibility until the topic has an accepted or edited question.
- Phase 6 routing backend is in progress:
  - Pure routing policy evaluator covers correct/confident advance, correct/unsure reinforcement, incorrect remediation, and max-remediation stuck-loop branches.
  - Routing service records learner attempts, updates per-concept mastery state, resolves eligible next concepts, resolves active remediation clips, and creates instructor-visible dashboard signals instead of looping indefinitely.
  - Routing repository queries only accepted/edited concepts and accepted/edited prerequisite edges for graph eligibility.
  - Learner remediation routing uses accepted/edited questions and remediation rules, accepted/edited concepts, and active clips only; flagged and superseded clips are excluded from learner routes.
  - Routing API endpoints exist for learner attempt submission and instructor routing-policy list/update.
  - Learner progress endpoint returns persisted per-concept mastery states for accepted/edited course concepts.
- Phase 8 instructor dashboard backend now exists:
  - Dashboard signal generation computes stuck-cohort, underperforming-content, and graph-drift proposals from real enrollments, attempts, learner mastery, reviewed concepts/edges, reviewed questions, active clips, and remediation mappings.
  - Existing Phase 6 stuck-loop rows in `dashboard_signals` are surfaced as open dashboard problems instead of being dropped before the dashboard UI exists.
  - Dashboard review API endpoints exist for refresh/list, accept, edit, dismiss, and manual learner override.
  - Accept/edit actions mutate the relevant underlying entity or policy path; dismiss resolves only the current signal row and does not permanently mute future recurrences.
  - Dashboard actions record whether they apply going forward or were explicitly requested as retroactive reprocessing.
- Phase 9 audit backend is in progress:
  - `audit_events` migration adds immutable course/artifact/action events with previous/new state snapshots, AI rationale, instructor notes, dashboard signal id, actor fields, and explicit scope.
  - Audit service and API can record and fetch trails by artifact or course.
  - Topic, concept, concept-edge, clip, question, dashboard-signal, and manual learner-override actions now emit audit events when production services are built through the dependency container.
  - Dashboard audit events distinguish `going_forward`, `retroactive_reprocess`, and `single_learner` scopes.

### Frontend
- Minimal Next.js app exists in `/web`.
- Health endpoint exists at `GET /api/health`, returning the shared health response schema.
- Homepage now provides a Phase 1 instructor ingestion UI: file upload, direct/YouTube URL submission, job refresh, status display, and transcript display after completion.
- Homepage now includes the Phase 2 editable topic outline UI once a transcript is available: generate outline, refresh topics, inline title/summary/time edits, Accept AI suggestion, Edit manually, Dismiss, Split, Merge next, boundary slider re-timing, and manual topic add form.
- Phase 2 outline UI includes a coverage-gap warning that detects source video ranges not covered by active topics, including gaps created by dismissing a topic. The warning reports the unassigned duration and exact time range so the instructor can consciously resolve or accept the gap.
- Phase 3 graph editor UI exists on the homepage:
  - Uses React Flow (`@xyflow/react`) for the visual concept/prerequisite graph canvas.
  - Provides graph generation and refresh actions once a course exists.
  - Displays graph warnings from the backend.
  - Keeps dismissed concepts and edges visible with muted styling.
  - Provides node-level Accept AI suggestion, Edit manually, and Dismiss actions.
  - Provides edge-level Accept AI suggestion and Dismiss actions.
  - Provides merge duplicate concept controls and add-edge controls; edges can also be created from the graph canvas connection gesture.
- Phase 3 graph editor UI can now load/generate a graph, visually inspect prerequisite edges, review concepts and edges, merge duplicate concepts, create new edges, and see backend graph warnings.
- Phase 3 graph editor UI now visibly blocks graph generation until at least one topic is accepted or edited, with a reviewed-topic count and instructions to use Accept AI suggestion or Edit manually in the topic outline first.
- Reviewed topics, concepts, and edges remain visible for traceability after Accept/Edit/Dismiss, but their accept buttons now change to disabled completed states (`Accepted`, `Edited`, or `Dismissed`) so instructors can see that the action persisted.
- Phase 4 clip spot-check UI is in progress on the homepage:
  - Reviewed topics show a generate-clips action.
  - Generated clips list time range, type, difficulty, concept-tag count, status, rationale, flag note, and re-cut provenance.
  - Instructors can flag a clip with notes and re-cut a clip with instructor notes.
  - Superseded clips remain visible for traceability but cannot be flagged or re-cut again.
  - Clip generation buttons now require at least one accepted/edited graph concept linked to the topic and show a per-topic blocked reason when missing.
  - Clip cards now include an inline preview player that plays the source video using the stored clip start/end timestamps; this is a scoped Phase 4 instructor spot-check addendum, not full Phase 7 learner-player work.
  - Local uploaded source videos are served through `GET /videos/{video_id}/media` for instructor clip preview; URL-ingested videos redirect to their source URI when previewed.
- Phase 5 assessment review UI now exists on the homepage:
  - Reviewed topics show assessment generation prerequisites: accepted/edited topic, accepted/edited linked concepts, and usable active/flagged clips.
  - Instructors can generate a question for a topic, review/edit the question body, question type, correct-answer JSON, confidence prompt, and remediation rules JSON.
  - Questions use the same Accept AI suggestion, Edit manually, Dismiss, and completed-state button pattern established in Phases 2 and 3, plus Regenerate.
  - The UI shows a per-topic learner-access gate status and keeps blocked topics visually explicit until a question is accepted or edited.
- Phase 6 routing UI is in progress on the homepage:
  - Routing Policy panel lists accepted/edited concepts and lets instructors configure confidence threshold, correct attempts for mastery, advancement mode, and max remediation attempts.
  - Learner Routing Simulator creates a valid demo learner enrollment and submits correct/confident, correct/unsure, and incorrect attempts against accepted/edited questions.
  - Simulator displays the autonomous route decision, mastery state, why-message, target concept/clip, and instructor signal id when a stuck-loop policy branch fires.
- Phase 7 learner experience UI is in progress on the homepage:
  - Learner-facing course surface reuses Phase 4 media-fragment clip playback and Phase 6 attempt/routing decisions.
  - Shows current topic clip, comprehension check, confidence/answer actions, neutral "Why this is next" route messaging, per-concept progress, and a mastery map.
  - Accessibility basics are included for the player surface: labeled player region, semantic form/fieldset controls, keyboard-operable buttons, `aria-live` route updates, and labeled topic/progress navigation.
- Phase 8 instructor dashboard UI now exists on the homepage:
  - Shows learner count, attempt count, open-signal count, and a cold-start "not enough learner data yet" state.
  - Lists stuck-cohort, underperforming-content, graph-drift, and Phase 6 stuck-loop signals as instructor problem cards.
  - Problem cards use the established Accept AI suggestion, Edit manually, and Dismiss review pattern, with optional instructor notes.
  - Each problem-card action defaults to "applies going forward" and includes an explicit "Reprocess in-progress learners" checkbox for retroactive action.
  - Manual learner override UI lets an instructor paste/select a learner and concept, then either send the learner back for remediation or skip ahead/mark mastered.
- Phase 9 traceability UI is in progress:
  - A shared traceability block now surfaces AI rationale, instructor action, and current status across topic, graph concept/edge, clip, question, and dashboard problem-card review surfaces.

### Data model
- Initial SQL migration exists at `/pipeline/migrations/001_initial_schema.sql`.
- Ingestion job migration exists at `/pipeline/migrations/002_ingestion_jobs.sql`.
- Migration covers PRD Section 9 entities: users, courses, videos, topics, concepts, concept_edges, clips, questions, remediation_rules, enrollments, learner_concept_mastery, attempts, dashboard_signals, and routing_policies.
- AI-generated vs. instructor-edited fields are represented with `ai_proposal`, `instructor_revision`, and `approved_at` columns on relevant reviewable artifacts.
- Concept graph is modeled with Postgres adjacency table `concept_edges`.
- Phase 1 transcription state is tracked in `ingestion_jobs`; completed transcripts are persisted on `videos.transcript`.
- Phase 2 topic review state is tracked on `topics.review_status` (`proposed`, `accepted`, `edited`, `dismissed`) plus `dismissed_at` and `updated_at`, while preserving `ai_proposal` separately from `instructor_revision`.
- Phase 3 graph review migration adds `review_status`, `dismissed_at`, and `updated_at` to `concepts` and `concept_edges`, plus `merged_into_concept_id` on `concepts`.
- Phase 4 clip review migration adds lightweight spot-check metadata to `clips`: `status` (`active`, `flagged`, `superseded`), `flagged_at`, `flag_note`, `superseded_by_clip_id`, `source_clip_id`, and `updated_at`.
- Phase 5 question review migration adds `review_status`, `dismissed_at`, and `updated_at` to `questions` so proposed, accepted, edited, and dismissed questions are traceable.

### AI agents implemented
- Segmentation agent exists. Production provider is OpenAI GPT-5.4 through a provider abstraction; deterministic local heuristic provider exists for tests/local development. Remaining target agents (per `plan.md`): clip extraction, concept-graph building, assessment generation, dashboard signal diagnosis. All LLM-powered agents should use OpenAI GPT-5.4 unless a later recorded architecture decision changes this.
- Concept graph agent backend exists. Production provider is OpenAI GPT-5.4 through a provider abstraction; deterministic local heuristic provider exists for tests/local development.
- Clip extraction agent backend exists. Production provider is OpenAI GPT-5.4 through a provider abstraction; deterministic local provider exists for tests/local development.
- Assessment generation agent backend exists. Production provider is OpenAI GPT-5.4 through a provider abstraction; deterministic local provider exists for tests/local development.

### Test coverage
- Shared package has a schema unit test.
- Web has a health route unit test.
- Pipeline has health endpoint, provider factory, and migration coverage tests.
- Phase 1 pipeline tests cover upload endpoint processing with a fixture file and fake ASR, unsupported upload failure, upload job queued → processing → complete transitions, URL job failure path, and transcript persistence through the internal transcript contract.
- Added regression coverage for browser CORS preflight to `POST /videos/url`.
- Added regression coverage for ASR transcript timestamp offset/merge behavior used by chunked transcription.
- Phase 2 tests added for topic range validation, repeated-intro ASR artifact filtering, fixture segmentation target duration, merge/split instructor revisions, topic edit traceability, and topic review API accept/edit/dismiss flow.
- Added regression coverage for Postgres `numeric`/Python `Decimal` topic timestamp parsing after human testing found a segmentation response crash.
- Added frontend regression coverage for detecting the unassigned time range left when a topic is dismissed from the active outline.
- Phase 3 backend tests added for DAG cycle rejection, graph proposal persistence, concept edit traceability, edge acceptance, concept dismissal with orphaned edge dismissal, duplicate concept merge, and graph API review flows. Frontend graph editor tests are not implemented yet.
- Phase 3 frontend tests added for graph model transformation, including dismissed concepts/edges remaining visible but muted.
- Added frontend regression coverage for graph generation prerequisite messaging when all topics remain proposed.
- Added frontend regression coverage for reviewed-state accept button labels and disabled behavior across proposed/accepted/edited/dismissed states.
- Phase 4 backend tests added for clean word/sentence boundary snapping, rejecting unknown concept tags, topic clip coverage without excessive gaps/overlaps, flag-to-recut supersession, clip API generate/flag/recut flow, and clip migration coverage.
- Phase 4 frontend tests added for reviewed-topic clip generation gating and superseded-clip spot-check action disabling.
- Phase 4 preview-player addendum tests added for local uploaded media serving and exact clip timestamp media-fragment URL generation.
- Phase 5 backend tests added for remediation target validation, generate/accept learner-gate flow, regenerate variant replacement, instructor-edit traceability, question migration coverage, and assessment API review/gate flow.
- Verification passed for the Phase 5 backend slice on 2026-07-12:
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
- Phase 5 frontend tests added for assessment generation prerequisites and the accepted/edited-question learner-access gate.
- Phase 6 backend tests added for deterministic routing branches, scripted learner sessions, active-clip remediation resolution, max-remediation stuck-signal creation, and routing API attempt/policy flows.
- Phase 6 frontend tests added for routing-policy validation and advancement-mode labeling.
- Phase 7 tests added for learner clip selection/mastery helpers, persisted learner progress API coverage, and Playwright full learner journey through remediation and advancement branches.
- Phase 8 backend tests added for signal-generation heuristics, existing Phase 6 stuck-loop signal surfacing, accept/edit/dismiss behavior, scoped dismissal recurrence, API signal actions, and manual learner override validation.
- Phase 8 frontend tests added for dashboard cold-start messaging, action-scope labeling, and signal card fallback text.
- Phase 9 tests added for audit migration coverage, audit API artifact lookup, full simulated audit-log completeness across review checkpoints, and the dashboard going-forward regression that must not mutate in-progress learner mastery.
- Verification passed after Phase 9 implementation on 2026-07-12:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `npm run test:e2e`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
  - `npm audit --audit-level=moderate` still reports the known PostCSS-through-Next moderate advisory; the suggested fix remains a breaking downgrade, so no automated fix was applied.
- Verification passed after Phase 8 implementation on 2026-07-12:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `npm run test:e2e`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
  - `npm audit --audit-level=moderate` still reports the known PostCSS-through-Next moderate advisory; the suggested fix remains a breaking downgrade, so no automated fix was applied.
- Targeted Phase 8 backend verification passed on 2026-07-12:
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run pytest tests/test_dashboard_signal_generation.py tests/test_dashboard_service.py tests/test_dashboard_api.py`
- Verification passed after Phase 7 implementation on 2026-07-12:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `npm run test:e2e`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
  - `npm audit --audit-level=moderate` still reports the known PostCSS-through-Next moderate advisory; the suggested fix remains a breaking downgrade, so no automated fix was applied.
- Verification passed after Phase 6 implementation on 2026-07-12:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
- Verification passed for the Phase 5 frontend slice on 2026-07-12:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
- Verification passed after Phase 5 implementation on 2026-07-12:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
- Verification passed after Phase 4 preview-player addendum on 2026-07-12:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
- Added Phase 4 frontend regression coverage for the reviewed-linked-concept prerequisite after human testing hit a 400 on a topic without accepted/edited concept tags.
- Added Phase 4 backend regression coverage for overlapping snapped clip proposals; next clip starts are normalized to the previous clean end boundary.
- Verification passed after Phase 4 snapped-overlap normalization fix on 2026-07-12:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
- Verification passed after Phase 4 reviewed-concept prerequisite UI fix on 2026-07-12:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
- Verification passed after Phase 4 clip extraction implementation on 2026-07-12:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
- Verification passed after reviewed-state button feedback fix on 2026-07-11:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
- Verification passed after Phase 3 graph prerequisite UX fix on 2026-07-11:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
- Verification passed for Phase 3 on 2026-07-11:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `npm audit --audit-level=moderate` still reports the known PostCSS-through-Next moderate advisory; the suggested fix remains a breaking downgrade, so no automated fix was applied.
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
  - `GET /courses/{course_id}/graph` returned 200 against the local Compose stack.
- Verification passed after coverage-gap warning fix on 2026-07-11:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
- Manual retry evidence on 2026-07-11: real lecture segmentation returned 7 active topics after instructor actions, with persisted states `proposed`, `accepted`, `edited`, and `dismissed`; dismissed source topics remained in the database for traceability.
- Verification passed on 2026-07-11:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
- Verification passed after the Decimal fix on 2026-07-11:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.
- Verification passed on 2026-07-11:
  - `npm run lint`
  - `npm run typecheck`
  - `npm run test`
  - `UV_CACHE_DIR=.uv-cache uv run ruff check .`
  - `UV_CACHE_DIR=.uv-cache uv run mypy app`
  - `UV_CACHE_DIR=.uv-cache uv run pytest`
  - `docker compose up --build -d`
  - `docker compose ps` showed Postgres, pipeline, and web healthy.
  - `npm run test:health` returned `web: ok` and `pipeline: ok`.

---

## Immediate Next Steps

1. User runs the Phase 3 human test checklist from `plan.md`.
2. If user confirms the human checklist passes, mark Phase 3 Complete.
3. After Phase 3 completion, move to Phase 4 clip extraction and tagging.
