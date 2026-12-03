---
title: Mentor — material open on screen
status: completed
revision: 1
source:
  type: direct-request
  ref: User conversation on main, 2026-12-03 (bug screenshots "Não foi possível verificar qual material você está lendo agora" and "Não consigo verificar qual trecho de código aparece nela"; decision "Sim, sob demanda"); parent Spec ../../spec.md revision 18
scope:
  - web/mentor-page-hint
  - intelligence/mentor
  - learning/mentor-context-provider
last_updated_at: 2026-12-03
---

# Objective

A learner reading a material asks the Mentor about it from the floating panel and gets an answer about that material. Today the Mentor answers that it cannot verify the page, the material or the code excerpt on screen.

Baseline (current source before this change):

- The web page hint names the page by matching the address against `ROUTES`. The material page is missing there, so no page name is sent. The server list of page labels lacks it too.
- The Learning context sends every available material of the Competência as `eligible_materials`. Nothing marks the material that is open.
- The Learning context never reads a material's text, so the writer cannot explain an excerpt of it.

Mode: **compact**. The change reads data Learning already owns and the material page already shows. It adds no persistence, REST operation, event or visible UI.

Canonical outcomes (PRD Intelligence, content 83099649, version 10, read in full on 2026-12-03):

- **RP-04 — partial, extended.** The current screen is a hint. The Mentor may consult "materiais de apoio e Atividades disponíveis" when relevant. The screen content is not sent automatically: the material text is read only for the material on screen, and it leaves the Shifu only when the answer goes to the writer.
- **RP-05 — unchanged.** Pedagogical limits apply. A material is support content, not an assessed Atividade.
- **RP-13 — unchanged.** Only the context needed for the interaction leaves the Shifu. The text is bounded and belongs to the material the learner opened.
- **JN-02 — unchanged.** The page hint journey keeps the parent contract.

This change refines [Mentor context revision 18](../../spec.md) and keeps its later changes in force. The base Spec is not edited.

# Scope

| Area / actor | Included | Excluded or deferred |
| --- | --- | --- |
| Web | The material route in `ROUTES`, so the hint names the material page | Sending page text, DOM content or screenshots from the browser |
| Intelligence | The label "Material de estudo de uma Competência"; writer guidance for the open material's title and text | Changing intent classification, local answers, quotas or the reviewer |
| Learning (owner of the data) | `current_material` (title) and `current_material_content` (text) for the released material on screen | New use cases, endpoints or persistence; materials of Competências that are not released; any material during a diagnostic |
| Failure handling | A material that cannot be read adds no text, as for Atividade questions | A new error state |

# Behavior Contract

| ID | RP / JN / source | Observable required behavior |
| --- | --- | --- |
| RF-01 | RP-04, JN-02 | On the material page, the page hint names the page `learningMaterial`. The server accepts it and shows the writer the label "Material de estudo de uma Competência". |
| RF-02 | RP-04 | When the hint carries a `material_id` that Learning released to the learner in the hinted Competência, the context carries one `current_material` fact with that material's title. Without a material hint, no `current_material` fact exists. |
| RF-03 | RP-04, RP-13 | In the same case, the context carries one `current_material_content` fact with the material's text, as the material page shows it. Text longer than 12,000 characters is cut there and ends with " […]". |
| RF-04 | RP-04, RP-05, RP-13 | No material text is read while the Habilidade is in diagnostic, for a material outside the released Competência, or when the material read fails. An unreleased material hint keeps the existing refusal of the hint. |
| RF-05 | RP-04 | The writer uses `current_material` to say which material is open, and `current_material_content` when the question refers to the page, the material or an excerpt of it, without saying that it cannot see the page. |

| ID | RF coverage | Given | When | Then | Checks |
| --- | --- | --- | --- | --- | --- |
| CA-01 | RF-01 | The address of a material page | The web looks up the page; the server reads the label | `learningMaterial`; "Material de estudo de uma Competência" | CI-01, CI-02 |
| CA-02 | RF-02, RF-03 | A learner in learning with a released Competência | A message with a Competência hint and no material; then with the hint of one of its materials | First: no `current_material` and no `current_material_content`. Second: exactly the title and exactly the seeded text of that material | CI-02 |
| CA-03 | RF-04 | A Competência that is not released | A message with one of its materials as hint | The hint is refused as today: no facts, a recoverable failed attempt, no model call | CI-02 |
| CA-04 | RF-05 | The writer instructions | Read by review | They describe both facts and when to use the text | CI-03 |

# Technical Contract

## Architecture Mapping

**Owner:** Learning owns the material facts; Intelligence owns the page label and writer guidance; the web owns route names. Rules: Web App Routing, UI Layer, Widget Testing, TypeScript Conventions, Python Conventions, Provision Layer, AI Layer.

**Selected approach:** follow the existing Atividade pattern. `LearningMentorContextProvider` already reads the questions of the Atividade on screen through `GetChoiceActivityUseCase`. It now reads the material on screen through the existing `GetMaterialDetailUseCase`, which applies the same release checks as the material page. Rejected: sending text from the browser (unverified and against RP-04), reading every material of the Competência (more context than needed, against RP-13), and a keyword rule that guesses whether the message mentions the page (fragile; the writer already decides from the question).

| Action | Boundary | Element / Path | Required change |
| --- | --- | --- | --- |
| Modify | Web route constants | `apps/web/src/constants/routes.ts` | Add `learningMaterial`, excluded from static route names |
| Modify | Intelligence page labels | `apps/server/src/shifu/intelligence/core/domain/structures/mentor_page.py` | Add the `learningMaterial` label |
| Modify | Learning provider | `apps/server/src/shifu/learning/providers/learning_mentor_context_provider.py` | Optional `material_detail` use case; `current_material` in `_eligible_entries`; `current_material_content_facts` |
| Modify | Composition | `apps/server/src/shifu/app.py` | Pass `GetMaterialDetailUseCase` to the provider |
| Modify | Writer prompt | `apps/server/src/shifu/intelligence/ai/agno/agents/mentor_writer_agent.py` | Paragraphs for both facts |
| Modify | Tests | `root-layout/tests/use-root-layout.test.ts`, `test_mentor_context_hint_schema.py`, `test_agno_process_mentor_response_workflow.py` | Proofs below |

Unchanged on purpose: `MentorContextSnapshot`, the hint schema, `PrepareMentorResponseUseCase`, the local route provider and the reviewer.

## Runtime Flow

1. The learner sends a message from the floating panel on a material page. The hint carries the page name and the goal, Habilidade, Competência and material identifiers from the address.
2. Learning validates the hint as today. For a released material it adds the title and the text.
3. A local answer uses neither fact. When the answer goes to the writer, the facts travel in its closed projection, and the writer uses them when the question refers to the material.

# Verification Contract

## Automated

### CI-01 — Web page lookup

**Criteria:** CA-01. **Proof:** `apps/web/src/ui/shared/widgets/layouts/root-layout/tests/use-root-layout.test.ts`.

```bash
cd apps/web && pnpm exec vitest run src/ui/shared/widgets/layouts/root-layout
```

### CI-02 — Server context through the workflow

**Criteria:** CA-01, CA-02, CA-03. **Proof:** `tests/intelligence/rest/schemas/test_mentor_context_hint_schema.py` and class `TestAgnoProcessMentorResponseWorkflowMaterialOnScreen` in `tests/intelligence/ai/workflows/test_agno_process_mentor_response_workflow.py`, with the real Learning context provider over disposable PostgreSQL. Regression: the rest of the workflow file and `tests/intelligence/core/use_cases/test_prepare_mentor_response_use_case.py`.

```bash
cd apps/server && uv run pytest tests/intelligence/ai/workflows/test_agno_process_mentor_response_workflow.py tests/intelligence/core/use_cases/test_prepare_mentor_response_use_case.py tests/intelligence/rest/schemas/test_mentor_context_hint_schema.py
```

### CI-03 — Static gates and prompt review

**Criteria:** CA-04. Ruff check and format on the changed server paths, basedpyright on them, `uv run poe check:architecture`; Biome, `tsc` and dependency-cruiser for the web. The prompt text is checked by review.

**Passing condition:** zero errors and zero warnings.

## Manual

### VM-01 — Ask about the open material

**Type:** Manual, optional for this compact change. On a running stack, open a material with a code excerpt, ask "qual material estou lendo?" and "explique o trecho de código da página" from the floating panel. Expected: the title, then an explanation of that excerpt. It needs a model call and quota, so it is recorded in Evaluation only when run.
