---
title: Mentor — material open on screen evaluation
status: completed
spec: ./spec.md
last_updated_at: 2026-12-03
---

# Current State

| Field | State |
| --- | --- |
| Implementation | Complete; CA-01..CA-04 (Spec revision 1) |
| Automated checks | 3/3 passed: CI-01 (EV-01), CI-02 (EV-02, EV-03), CI-03 (EV-04, EV-05) |
| Manual checks | VM-01 not run: it needs a live model call and quota |
| Visual checks | Not applicable: no visible UI change |
| Independent review | Not run for this compact change |
| Blockers | None |
| Candidate | Branch `main`, base `ca344bd1`, uncommitted. Another session is editing the same files in this working tree to add page links (`page_links` facts, the reviewer link rule, the answer-block link resolver and `prepare_mentor_response_use_case.py`). Those hunks are not part of this change |

# Progress

| CA | RF coverage | Implementation | Verification | Checks / evidence | Remaining work |
| --- | --- | --- | --- | --- | --- |
| CA-01 | RF-01 | Complete | Passed | CI-01, CI-02; EV-01, EV-02 | None |
| CA-02 | RF-02, RF-03 | Complete | Passed | CI-02; EV-02 | None |
| CA-03 | RF-04 | Complete | Passed | CI-02; EV-02 | None |
| CA-04 | RF-05 | Complete | Passed | CI-03; EV-05 | VM-01 would show the writer's actual answer |

# Check Results

| EV | Check / type / CA coverage | Status | Candidate, date and environment/fixtures | Command / procedure and working directory | Observations, artifacts and limits |
| --- | --- | --- | --- | --- | --- |
| EV-01 | CI-01 / Automated / CA-01 | Passed | Uncommitted candidate on `main`, 2026-12-03 | `cd apps/web && pnpm exec vitest run src/ui/shared/widgets/layouts/root-layout` | 2 files, 26 tests passed, including the material address |
| EV-02 | CI-02 / Automated / CA-01..CA-03 | Passed | Same candidate; disposable PostgreSQL and Redis from the test fixtures; real Learning context provider and Curriculum content | `cd apps/server && uv run pytest tests/intelligence/ai/workflows/test_agno_process_mentor_response_workflow.py tests/intelligence/core/use_cases/test_prepare_mentor_response_use_case.py tests/intelligence/rest/schemas/test_mentor_context_hint_schema.py` | 198 passed in 298 s, none skipped. The material class asserts no material facts without a material hint, then exactly the title and the seeded text with it; an unreleased Competência keeps the refused hint, a failed attempt and no model call. The run included the other session's uncommitted page-link edits in the same files |
| EV-03 | CI-02 / Automated / CA-02, CA-03 | Passed | Same candidate, after formatting the test file | `cd apps/server && uv run pytest "tests/intelligence/ai/workflows/test_agno_process_mentor_response_workflow.py::TestAgnoProcessMentorResponseWorkflowMaterialOnScreen"` | 2 passed. Formatting changed only line breaks in this class |
| EV-04 | CI-03 / Type, lint, format, architecture | Passed | Same candidate | `cd apps/server && uv run ruff check --no-fix <6 paths>`, `uv run ruff format --check <6 paths>`, `uv run basedpyright <6 paths>`, `uv run poe check:architecture`; `cd apps/web && pnpm check:lint`, `pnpm check:types`, `pnpm check:architecture` | Ruff clean; basedpyright 0 errors, 0 warnings, 0 notes; tach "All modules validated"; Biome 962 files clean; `tsc` clean; dependency-cruiser no violations |
| EV-05 | CI-03 / Review / CA-04 | Passed | Same candidate | Read `mentor_writer_agent.py` | Paragraphs for `current_material` and `current_material_content` are present; the writer is told to explain the asked excerpt and not to claim it cannot see the page |

# Findings

| ACH | Problem / evidence / affected CA | Severity | Affected checks | Status / correction / verification |
| --- | --- | --- | --- | --- |
| ACH-01 | The material route was missing from `ROUTES` and the server labels, so the Mentor said it could not verify the page (CA-01) | high | EV-01, EV-02 | Resolved |
| ACH-02 | The open material was not marked and its text never reached the writer (CA-02) | high | EV-02 | Resolved |

# Lessons

- A page added under `apps/web/src/routes` must also enter `ROUTES` and `MENTOR_PAGE_LABELS`, or the Mentor loses its page hint there.

# Delivery

Local only. Publication is not applicable until the user asks for a commit or pull request.

# Handoff

- Dirty paths of this change: `apps/web/src/constants/routes.ts`, `apps/web/src/ui/shared/widgets/layouts/root-layout/tests/use-root-layout.test.ts`, `apps/server/src/shifu/app.py`, `apps/server/src/shifu/intelligence/core/domain/structures/mentor_page.py`, `apps/server/src/shifu/intelligence/ai/agno/agents/mentor_writer_agent.py` (material paragraphs), `apps/server/src/shifu/learning/providers/learning_mentor_context_provider.py` (material parts), `apps/server/tests/intelligence/ai/workflows/test_agno_process_mentor_response_workflow.py` (material wiring and class), `apps/server/tests/intelligence/rest/schemas/test_mentor_context_hint_schema.py`, and this folder.
- Shared files also hold another session's page-link hunks; stage by hunk when committing.
- No sessions or ports were started by this task beyond the test fixtures, which stopped on their own.
