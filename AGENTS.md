## Project Documents & Reading Order

1. **`implementation.md`** — read this first, every session. It is the live source of truth for what actually exists right now, what phase is active, and what's next. Trust this over your own memory of prior sessions.
2. **`plan.md`** — the phased build plan. Tells you what the current and next phases require, and what their automated/human tests are.
3. **`prd.md`** — the full product spec: features, tech stack rationale, data model, success criteria. Consult this for *why* a feature works the way it does, and for detail `plan.md` doesn't repeat.

If anything in these three documents conflicts, `implementation.md` wins for "what currently exists," but flag the conflict to the user rather than silently picking a side — it likely means one of the docs is stale and needs updating per the rules below.

---

## Core Working Principles

- **No time pressure on this project.** This started as a hackathon idea but is now being built as a real product with no deadline constraint. Do not cut corners, skip tests, or simplify scope because of an assumed time limit. If a phase in `plan.md` seems rushed or under-specified for a proper implementation, say so and propose a better-scoped version rather than just building the minimal version silently.
- **Human-in-the-loop is a product requirement, not just a feature.** Every piece of AI-generated content that reaches a learner or gets acted on by the dashboard must go through the `Accept / Edit / Dismiss` pattern described in `prd.md` Section 5. When implementing any new AI-generated artifact, ask: "what is the review checkpoint for this, and does it use the standard pattern?" If you're not sure, ask rather than assume full autonomy is fine.
- **Don't mark a phase complete unilaterally.** A phase in `plan.md` is complete only when: deliverables exist, automated tests pass, AND the user has personally confirmed the human test checklist. After finishing the buildable parts of a phase, run and show the automated test results, then **present the human test checklist from `plan.md` to the user verbatim** and wait for their confirmation before updating `implementation.md` to "Complete."
- **Commit at meaningful checkpoints.** Git is initialized by the user. Going forward, commit work at meaningful checkpoints, at the end of each phase at minimum, unless the user explicitly asks not to commit.

---

## Updating `implementation.md` (do this constantly, not just at phase-end)

Update this file whenever any of the following happens — don't batch it up for later:

- A phase's status changes (`Not started` → `In progress` → `Automated tests passing / awaiting human confirmation` → `Complete`).
- A concrete architecture/stack decision is made (record it in "Confirmed Architecture Decisions" with a one-line rationale and date — this includes anything left open in `prd.md` Section 8, like the graph storage approach or ASR provider).
- Anything is actually built — update "What Exists Right Now" immediately, concretely (not "segmentation mostly done" — say what functions/endpoints/UI exist and what's stubbed).
- A test suite changes meaningfully (new coverage, or a previously-passing test now fails).
- A new risk or issue is discovered that isn't already in `prd.md` Section 12.
- The plan diverges from what `plan.md` or `prd.md` currently say (see next section — this also triggers updates to those files).

Treat `implementation.md` as what you'd want to read if you had zero memory of this project and needed to resume work in five minutes. Vague status updates defeat the purpose of this file.

---

## Keeping `prd.md` and `plan.md` in Sync When Direction Changes

If the user decides to change direction — a different tech stack, a different scope, a feature reprioritized, a phase restructured — **do not just make the change and move on.** Do this instead:

1. Make the change.
2. Log it in `implementation.md` under "Scope Decisions & Deviations," with what changed and why.
3. **Update `prd.md` and/or `plan.md` directly** so they reflect the new reality — don't leave them stale. For example: if the user swaps Neo4j for a Postgres-only graph approach, update `prd.md` Section 8's table and Section 9's data model description accordingly, and update `plan.md` Phase 3's deliverables to match.
4. If the change affects success criteria, non-goals, or the human-in-the-loop principle itself, flag this explicitly to the user before proceeding — those are foundational, not incidental, and deserve a deliberate decision rather than a quiet edit.

The goal is that the user should never need to manually edit `prd.md` or `plan.md` themselves to keep them accurate — that's your job, triggered automatically by direction changes, not something they need to remember to ask for.

---

## Testing Discipline

- Write automated tests as part of building each phase's deliverables, not after, per `plan.md`'s per-phase test sections.
- AI-generated content (segmentation, graph, clips, questions, dashboard diagnoses) is not strictly deterministic — don't write brittle exact-match tests against LLM output. Use the rubric/quality-bar approach from `prd.md` Section 11 (structural/schema validation via automated tests; qualitative judgment via the human test checklists).
- Never skip or comment-out a failing test to make a phase look done. If a test can't reasonably pass yet, say so plainly and explain why.

---

## Communicating With the User

- After completing the buildable portion of a phase, give a concise summary of what was built, the automated test results, and then the human test checklist from `plan.md` — clearly separated so the user knows exactly what to go try themselves.
- If you're uncertain whether something satisfies the human-in-the-loop principle, or whether a scope decision is a "quiet implementation detail" vs. something that should update `prd.md`, ask rather than guess — this project explicitly values getting this right over moving fast.
- Don't reference "hackathon," "MVP," or "time constraints" as a reason to cut scope anywhere in this project. That framing no longer applies (see Core Working Principles above).
