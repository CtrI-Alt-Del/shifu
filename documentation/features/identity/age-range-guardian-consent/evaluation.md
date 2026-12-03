---
title: SHIFU-137 — faixa de idade e consentimento do responsável evaluation
status: in_progress
spec: ./spec.md
last_updated_at: 2026-12-03
---

# Current State

| Field | State |
| --- | --- |
| Implementation | Complete for contract revision 3 |
| Automated checks | CI-01..CI-12 passed |
| Type / lint / complexity | Types and lint passed (EV-32); configured complexity lint passed, no metrics tool |
| Manual checks | 1/1 passed (VM-01, EV-16 and EV-23) |
| Visual checks | Not applicable (Spec: no screen design changes) |
| Independent review | Revision 2: PASS (ACH-16..ACH-18). Later changes: PASS after corrections (EV-29, EV-31) |
| Blockers | A required check of the pull request fails on web new-code coverage; the check itself is its record |
| Candidate | `feat/shifu-137` from `cf11f1ec`, 2026-12-03; contract revision 3 |

# Progress

| CA | RF coverage | Implementation | Verification | Checks / evidence | Remaining work |
| --- | --- | --- | --- | --- | --- |
| CA-01 | RF-01 | Complete | Passed | EV-17, EV-18 | None |
| CA-02 | RF-02 | Complete | Passed | EV-01, EV-05 | None |
| CA-03 | RF-03 | Complete | Passed | EV-01, EV-05 | None |
| CA-04 | RF-04 | Complete | Passed | EV-01, EV-05 | None |
| CA-05 | RF-05 | Complete | Passed | EV-02, EV-05 | None |
| CA-06 | RF-06 | Complete | Passed | EV-02, EV-05, EV-06, EV-16 | None |
| CA-07 | RF-06 | Complete | Passed | EV-02, EV-05 | None |
| CA-08 | RF-07 | Complete | Passed | EV-02, EV-05, EV-16 | None |
| CA-09 | RF-08 | Complete | Passed | EV-03, EV-05 | None |
| CA-10 | RF-09 | Complete | Passed | EV-03, EV-05 | None |
| CA-11 | RF-09 | Complete | Passed | EV-03, EV-05 | None |
| CA-12 | RF-09 | Complete | Passed | EV-05 | None |
| CA-13 | RF-09 | Complete | Passed | EV-03, EV-05 | None |
| CA-14 | RF-10 | Complete | Passed | EV-03, EV-05 | None |
| CA-15 | RF-11 | Complete | Passed | EV-03, EV-05, EV-16 | None |
| CA-16 | RF-11 | Complete | Passed | EV-17, EV-18, EV-19, EV-23 | None |
| CA-17 | RF-12, RF-13 | Complete | Passed | EV-04, EV-05, EV-16 | None |
| CA-18 | RF-12 | Complete | Passed | EV-17, EV-18 | None |
| CA-19 | RF-12 | Complete | Passed | EV-04 | None |
| CA-20 | RF-13 | Complete | Passed | EV-17, EV-19, EV-23 | ACH-16 accepted limit (revision 3) |
| CA-21 | RF-13 | Complete | Passed | EV-17, EV-19 | None |
| CA-22 | RF-14 | Complete | Passed | EV-02, EV-05, EV-08 | None |
| CA-23 | RF-15 | Complete | Passed | EV-05 | None |
| CA-24 | RF-16 | Complete | Passed | EV-02, EV-05 | None |
| CA-25 | RF-17 | Complete | Passed | EV-02, EV-04, EV-05 | None |
| CA-26 | RF-18 | Complete | Passed | EV-06, EV-07 | None |
| CA-27 | RF-19 | Complete | Passed | EV-09, EV-16 | None |
| CA-28 | RF-19 | Complete | Passed | EV-09, EV-16 | None |
| CA-29 | RF-11 | Complete | Passed | EV-17, EV-18, EV-19 | None |

# Check Results

| EV | Check / type / CA coverage | Status | Candidate, date and environment/fixtures | Command / procedure and working directory | Observations, artifacts and limits |
| --- | --- | --- | --- | --- | --- |
| EV-01 | CI-01 / Automated / CA-01..04 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; mocked ports | `apps/server`: `uv run pytest -p no:tach tests/identity/core tests/core/identity tests/communication/core tests/identity/providers` | 414 passed (EV-01..04 and EV-06 share this run). CA-01 status code is covered by EV-05 and ACH-01. |
| EV-02 | CI-02 / Automated / CA-05..08, 22, 24, 25 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; mocked ports | Same run as EV-01 | Existing deletion assertions unchanged; one case added. |
| EV-03 | CI-03 / Automated / CA-09..11, 13..16 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; mocked ports | Same run as EV-01 | Includes the thirty-day cut added for ACH-07. |
| EV-04 | CI-04 / Automated / CA-17..20, 25 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; mocked ports | Same run as EV-01 | CA-19 proven with mocks only, as planned. |
| EV-05 | CI-05 / Automated integration / CA-01..18, 22..25 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; PostgreSQL Testcontainer | `apps/server`: `uv run pytest -p no:tach -p no:randomly tests/identity/server/controllers tests/shared/rest/handlers/test_app_error_handler.py` | 173 passed, no skips, 377 s, after all corrections. Earlier run: 165 passed, 2 failed (a wrong event name in a new test, fixed; ACH-12). |
| EV-06 | CI-06 / Automated / CA-06, 21, 26 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; mocked ports | Same run as EV-01 | Renderer is mocked in unit tests; real rendering is covered by EV-07. |
| EV-07 | CI-07 / Automated real Inngest / CA-16, 21, 26 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; disposable Inngest and PostgreSQL | `apps/server`: `SHIFU_RUN_REAL_INNGEST_TESTS=1 uv run pytest` on communication deliver, purge and cancel jobs and identity record-delivery-state job | Part of an 11-passed run, no skips. Deliver and purge reran after corrections (EV-08). Cancel and record-delivery results retained: their dependencies did not change. |
| EV-08 | CI-08 / Automated real Inngest / CA-20, 22 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; disposable Inngest and PostgreSQL | `apps/server`: same flag on identity expiry and erasure-sweep jobs, with communication deliver and purge | 9 passed, no skips, 163 s, after all corrections. |
| EV-09 | CI-09 / Automated web / CA-27, 28 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; local services | Vitest on register, confirm-email and privacy-policy widgets; `playwright test` on `register-page`, `register-confirmation-auth-api`, `sign-in-auth-api`, `privacy-policy-page` | Vitest 18 passed (builder also ran 29 across 9 files). Playwright 21 passed. Retained after server-only corrections: the BFF already sends JSON `true`. First attempt failed on a missing browser binary and the default fixture database port; Chromium installed and `BETTER_AUTH_DATABASE_URL` exported. |
| EV-10 | CI-10 / Automated email package | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02 | `pnpm --dir packages/email check:code`, `check:types`, `build` | All pass; only the six new generated files differ in `generated/`. |
| EV-11 | CI-11 / Types | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02 | `apps/server`: `uv run poe check:types`; `pnpm --filter web check:types` | 0 errors, 0 warnings. |
| EV-12 | CI-11 / Lint and format | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02 | `ruff check --no-fix` and `ruff format --check` on 161 changed Python files; `biome check` on changed web, package and script files | Clean. |
| EV-13 | CI-11 / Complexity | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02 | Ruff C90 and Biome rules within EV-12 | Configured complexity lint only. No dedicated metrics tool exists: not a quantitative score. |
| EV-14 | CI-11 / Architecture, build, test integrity | Failed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02 | `uv run poe check:architecture`, `uv run poe build`, `pnpm --filter web build`, `pnpm check:test-integrity` | Architecture and both builds pass. Test integrity fails on 8 test files this change does not touch (ACH-13). |
| EV-15 | CI-12 / Migration | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; disposable `pgvector/pgvector:0.8.1-pg17` on port 55437 | `alembic upgrade head`, `downgrade -1`, `upgrade head`, `alembic check` | Revision `c7955d7bd4a1`. No drift; checks and indexes present. Downgrade with a teen account fails with the intended message. |
| EV-16 | VM-01 / Manual / CA-06, 08, 15..17, 27, 28 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; Docker Compose services, web dev server, Playwright CLI, BFF-secret calls | Register teen, confirm, request, authorize, sign in, revoke | Registration request carried `teen`, acceptance and `1.1`. Confirmation redirected to `/pending-confirmation` with only the pending cookie and no console error; the development-only duplicate request was held back (ACH-09). The consent handle came from a `guardian-pending` sign-in. Authorized account reached `/`. Revocation ended the session; the notice was delivered and purged. No link token in API or web logs. First revocation left the erasure incomplete (ACH-08); after the fix, a second API-driven run completed the erasure with no pending participant. Later review corrections do not change this path and are covered by EV-05. |
| EV-17 | CI-01..04, CI-06 / Automated | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, revision 2, 2026-12-02; mocked ports | `apps/server`: same command as EV-01 | 423 passed. Supersedes EV-01..04 and EV-06. |
| EV-18 | CI-05 / Automated integration | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, revision 2, 2026-12-02; PostgreSQL Testcontainer | Same command as EV-05 | 174 passed, no skips. Run before the sweep-order correction (ACH-17), which no controller reaches. |
| EV-19 | CI-07, CI-08 / Automated real Inngest / CA-16, 20..22, 26, 29 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, revision 2, 2026-12-02; disposable Inngest and PostgreSQL | Deliver, purge, identity expiry and erasure-sweep job files | First run: 9 passed, 2 failed through faults in the new tests (a delivered notice is already deleted; a seeded active account lacked its confirmation date). Corrected: 11 passed, no skips. Sweep file reran after ACH-17: 4 passed. Cancel and record-delivery results retained from EV-07. |
| EV-20 | CI-11 / Types, lint, format, architecture, build | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, revision 2, 2026-12-02 | `uv run poe check:types`, `check:architecture`, `build`; `ruff check --no-fix` and `format --check` on 168 changed Python files | 0 errors, 0 warnings. Types, lint, format and architecture reran after ACH-17. Web checks retained from EV-11, EV-12, EV-14: no web file changed. |
| EV-21 | CI-11 / Test integrity | Failed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, revision 2, 2026-12-02 | `pnpm check:test-integrity` | Same 8 files as EV-14, none touched or created by this delivery (ACH-13). |
| EV-22 | CI-12 / Migration | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, revision 2, 2026-12-02; disposable `pgvector/pgvector:0.8.1-pg17` on port 55437 | `alembic upgrade head`, `downgrade 68a0f6f8da8a`, `upgrade head`, `check` | Revisions `c7955d7bd4a1` and `cdf474490f83`; no drift; new check constraint present. Controlled downgrade failure with a teen account retained from EV-15: the first revision did not change. |
| EV-23 | VM-01 / Manual / CA-08, 15..17 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, revision 2, 2026-12-02; Docker Compose services, API, web dev server, Playwright CLI, BFF-secret calls | Register and confirm by API, request, authorize, sign in on screen, revoke | Authorization left no sealed copy. Sign-in reached the learner home. After revocation the same cookie showed the public page. Erasure completed, no pending participant, notice delivered and removed, no link token in logs. Registration and confirmation screens were not driven again; EV-16 is retained for them (CA-06, 27, 28), as no web file changed. |
| EV-24 | CA-28 / Automated and manual / ACH-09 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; web dev server, API, Mailpit, Playwright CLI | `vitest run` on the confirm-email page; `pnpm check:types`; `biome check` on its folder; `pnpm check:architecture`; `playwright test identity/confirm-email-page.test.ts` on port 7123; register and open the link for one adult and one teen | New tests failed before the fix (2 of 7) and 7 of 7 passed after. 2 browser tests passed. Adult: one request, "Conta confirmada". Teen: one request, redirected to `/pending-confirmation`, with `429` console errors from the pending status call (ACH-19). Test accounts `shifu137.fix.*` remain in the local database. |
| EV-25 | ACH-19 / Automated and manual | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; web server on port 7123 for the API tests, web dev server for the browser | `playwright test identity/register-confirmation-auth-api.test.ts`; `pnpm check:types`; `biome check`; `pnpm check:architecture`; pending screen left open for about two minutes | New test failed at request 11 before the change. With it, one run passed 6 of 6, including 120 accepted reads and `429` on the next. Browser: 14 reads, all `200`, from 1s to 117s. Other runs failed: immediate repeats hit the full loopback limit of other paths (`429`), and one run returned `503` in four tests with no cause identified. |
| EV-26 | conclude-spec / Automated | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02; `git fetch origin main` brought no new commits | Email `check:code`, `check:types`, `build`; web `check:types`, `check:lint`, `check:architecture`, `build`; `vitest run src/ui/identity src/ui/shared/contexts`; `pytest tests/communication`; the polling API test alone | Generated HTML matches source. 133 web tests, 221 communication tests and the polling test passed. The web identity tests ran before the ACH-21 and ACH-22 fixes, which touch no file they cover. |
| EV-27 | CI-11 / Test integrity | Failed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02 | `pnpm check:test-integrity` | Same 8 files as EV-14 and EV-21 (ACH-13). |
| EV-28 | CI-07 / Real Inngest delivery job | Blocked | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02 | `test_deliver_communication_job.py` | 4 skipped: port 7777 is in use by the user API. EV-19 predates the email restyle and footer change, so it is stale for the rendered copy. |
| EV-29 | ACH-19 / Automated and independent recheck | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-02 | New API test `does not rate limit the pending status the waiting screen polls`, with `cooldown through the BFF`; web `check:types`, `check:lint`, `check:architecture`, `build`; Implementation Reviewer recheck | The test found a limiter row before the change; both tests passed after. Reviewer PASS on the corrections for ACH-19, ACH-21, ACH-22 and ACH-23. Supersedes the limit of 120 in EV-25 and the polling test in EV-26. |
| EV-30 | CI-07 / Real Inngest delivery job | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-03; port 7777 freed by the user | `SHIFU_RUN_REAL_INNGEST_TESTS=1 pytest tests/messaging/inngest/jobs/communication/test_deliver_communication_job.py` | 4 passed with the restyled e-mails and the new guardian footer. Closes EV-28. |
| EV-31 | CI-11 / Tests moved for ACH-13 | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-03 | `pytest` on the export controller test and the Mentor response workflow file; `vitest run src/routes/api/tests`; `playwright test` on `sign-in-auth-api` and `register-confirmation-auth-api`; temporary removal of the loopback trust | 6 controller, 48 workflow (before removing a duplicate case, leaving the file unchanged), 6 route, 9 sign-in and 6 registration tests passed. The loopback test failed with the trust removed, then the source was restored. Independent review: PASS with coverage losses (ACH-26). |
| EV-32 | CI-11 / Test integrity, types, lint, format, architecture, build | Passed | `feat/shifu-137` at `cf11f1ec` plus uncommitted diff, 2026-12-03; `git fetch origin main` brought no new commits | `pnpm check:test-integrity`; server `check:types`, `check:architecture`, `build`; `ruff check --no-fix` and `format --check` on 169 changed Python files; web `check:types`, `check:lint`, `check:architecture`, `build` | 598 test files allowed; zero errors and warnings. No quantitative complexity tool. |
| EV-33 | ACH-26 / Restored coverage | Passed | `feat/shifu-137` after `c796fb41`, 2026-12-03 | `pytest` on the export controller and Mentor response workflow files; `vitest run src/routes/api/tests`; server types, `ruff`; web types, lint, architecture; `check:test-integrity`; temporary mutations of the three guarded behaviors | 57 server tests passed, then the 5 tightened cases passed again; 10 route tests passed; 599 test files allowed. Each mutation made its test fail and the source was restored. Independent review: PASS; its findings on weak assertions were fixed. |
| EV-34 | ACH-27 / Cancellation wait | Passed | `feat/shifu-137` after `10040531`, 2026-12-03 | Idle-CPU assertion added to the export controller cancellation test and run before and after the fix; temporary removal of the shield; the removed wait tests run once from a scratch folder; `pytest` on the export, admission and Mentor stream controllers and the account activity gates; `ruff`, `basedpyright`, `check:architecture`, `check:test-integrity` | Before the fix the wait nested 124 calls deep during the existing test and both new assertions failed. After it, 21 tests passed. Removing the shield made the test fail. The 4 scratch cases passed, including repeated direct cancellation and a work error after cancellation; they are not part of the repository. Static checks clean; 599 test files allowed. Independent review: PASS. |
| EV-35 | ACH-28 / Cancellation during the lock release | Passed | `feat/shifu-137` after `a0d17d7f`, 2026-12-03 | Slow release tests on the export controller (normal exit) and the Mentor stream controller (exit after an error), run before and after the fix, with each exit reverted in turn and five repeats; scratch check of a failing release; `pytest` on the export, admission and Mentor stream controllers and the account activity gates; `ruff`, `basedpyright`, `check:architecture`, `check:test-integrity` | Both tests failed before the fix with the event loop blocked. After it, 23 tests passed and the two new ones passed five more times. Reverting either exit made one test fail. The scratch check ended with the release error; it is not part of the repository. Static checks clean; 599 test files allowed. No independent review of this change. |
| EV-36 | CI-11 / Web coverage of the guardian pending branches | Passed | `feat/shifu-137` after `bf599e15`, 2026-12-03; local development database | New `guardian-pending-route-handlers.test.ts`, run with coverage and three more times; two temporary mutations of the pending branches; web `check:types`, `check:lint`, `check:architecture`; `check:test-integrity`; the other API route tests | 5 tests passed each time and the targeted lines of both auth providers ran. Each mutation made a test fail and the source was restored. Static checks clean; 600 test files allowed. 4 of 6 cases in `account-deletion-route-handlers.test.ts` failed locally with `503`, also when that file ran alone; the cause was found afterwards: the local database holds a signing key encrypted with the development secret, which the test secret cannot decrypt. All 6 cases and the 5 new ones passed on a throwaway migrated database. Pre-existing, local only. No independent review of this change. |

Visual obligations: none. Manual obligations: one journey, VM-01.

# Findings

| ACH | Problem / evidence / affected CA | Severity | Affected checks | Status / correction / verification |
| --- | --- | --- | --- | --- |
| ACH-01 | Spec CA-01 said `400 validation_error`; the sign-up contract gives `422 invalid_input`. | Contract conflict | CA-01 / EV-18 | Resolved by revision 2. |
| ACH-02 | A repeated refusal or revocation yields `invalid`, not `used`, because closure removes the links. | Contract conflict | CA-18 / EV-18 | Resolved by revision 2. |
| ACH-03 | Notice data could remain about 49 h: cleanup counted from message creation. | Medium | CA-20, CA-21 / EV-17, EV-19 | Resolved. Expiry at closure plus 24 h, 30 min margin, cleanup every 15 min; outage limit accepted by the user. |
| ACH-04 | The only revocation link was lost if queueing the confirmation failed. | High | CA-16, CA-29 / EV-17..EV-19 | Resolved. Sealed copy and durable retry. |
| ACH-05 | One notice that could not be opened or cleared stopped the retry batch, and could fail a committed closure with 503. Reviewer F4. | Low | CA-20 / EV-04 | Resolved. Dispatch never raises; unit test added. |
| ACH-06 | `Literal[True]` accepted `1` as acceptance, declaration or confirmation. Reviewer finding. | Low | CA-01, CA-15 / EV-05 | Resolved. Only JSON `true` is accepted; controller test added. |
| ACH-07 | A live link could authorize after 30 days if the expiry job had not run. Reviewer F5. | Low | CA-22 / EV-03 | Resolved. Status, request and link assessment enforce the limit. |
| ACH-08 | The guardian erasure ID had no valid UUID version, so the BFF answered 400 and the erasure could not complete. Found by VM-01. | High | CA-17 / EV-16 | Resolved. Version 4 bits set; unit and controller assertions added; erasure completed end to end. |
| ACH-09 | In the web dev server, StrictMode sent `/confirm-email` twice and the page showed "Link já utilizado", for adults too; a teen was not sent to the pending screen. The effect predates this change. | Low, pre-existing, development only | CA-28 / EV-16, EV-24 | Resolved on user request after revision 3. Repeated effect runs now share one request; two Strict Mode hook tests added. |
| ACH-10 | The pending screen tells a teen awaiting the guardian that the link could not be delivered, and resend does nothing. | Medium, UX gap | RF-19 / EV-16 | Accepted until SHIFU-134 in the approved revision 2. |
| ACH-11 | The built web server returns 500 on every page, identically on a clean checkout of `cf11f1ec`. | High, pre-existing | None of this Spec | Outside scope; separate task suggested. |
| ACH-12 | `test_should_persist_each_appearance_without_current_password[system]` returned 401 once. | Low, unrelated flake | EV-05 | Passed on rerun and in the final 173-test run. |
| ACH-13 | `pnpm check:test-integrity` rejected 8 existing test files under server providers and AI, and web provision. | Pre-existing | CI-11 / EV-14, EV-31, EV-32 | Resolved by user decision on 2026-12-03 to move or delete them here. Cases moved to the export controller, a web route handler test and the sign-in API test; six files deleted (ACH-26). The checker is unchanged. |
| ACH-14 | Test gaps: link URLs and queue failure of the delivery workflow, legacy pending account over HTTP, e-mail reuse after expiry, simultaneous authorize and refuse. Reviewer F6, F7. | Medium test gap | CA-05, CA-16, CA-22 / EV-05 | Resolved. Controller tests added. |
| ACH-15 | A teen awaiting the guardian cannot recover a forgotten password. Reviewer F3. | Observation | RF-07 | No change. Identity PRD RP-04 allows recovery only for active and awaiting-confirmation accounts, and limits the awaiting-guardian access. |
| ACH-16 | If Communication accepts a closure notice but the sealed copy stays, and delivery ends before a later retry, the teen gets the e-mail again; it can repeat while removal keeps failing. The delivered message row that prevents duplicates is deleted. Inferred from code, not reproduced. | Low, contract conflict | CA-20, RP-05 | User accepted the limit on 2026-12-02; recorded in revision 3, approved by the user on 2026-12-02. No code change. |
| ACH-17 | A failure in unrelated sweep housekeeping would also delay erasing due notices. | Low | CA-20 / EV-17, EV-19 | Resolved. Erasure runs first in its own transaction; unit test added. |
| ACH-18 | Failed retries of both messages leave no log or metric; a confirmation that always fails repeats unnoticed. | Low, observability | CA-29 | Open, not blocking; follow-up task suggested. |
| ACH-19 | The pending screen asks for its status every 10 seconds, but `/api/auth/pending-confirmation` has the default limit of 10 requests per 5 minutes, counted per client address. Measured in a browser on 2026-12-02: 10 requests accepted from 10s to 98s, then `429` from 107s, and the screen shows "Não foi possível atualizar a confirmação". Limit and polling predate this change. | Medium, pre-existing | RF-19 / EV-24 | Reopened by independent review: a limit of 120 only delayed the `429` to about 20 minutes. Resolved by user decision on 2026-12-02: `/pending-confirmation` is not rate limited, in `better-auth-provider.ts` (EV-29). Consequence: no application layer limits this route, and anyone with a valid pending cookie can make it read the web database and call Identity repeatedly. Risk is load, not data exposure. No Spec revision: the Spec sets no limit for this route. |
| ACH-20 | The email design system restyle changed the shared layout and all six templates, including three that existed before. Requested by the user without Penpot; visual maintenance outside this Spec. EV-10 no longer describes the generated files. | Information | RF-18 / EV-26 | Recorded. No Spec revision needed. |
| ACH-21 | The guardian request used the default footer, which tells the reader to ignore the e-mail if they did not ask for it. The guardian never asks. | Low | RF-18 / EV-26 | Fixed: neutral footer. |
| ACH-22 | The polling test used an address range that account fixtures also use and clean by prefix. | Low, test determinism | EV-26 | Fixed: `192.0.2.x`. |
| ACH-23 | Three staging settings tests of the push public key controller did not set `SHIFU_CLOSURE_NOTICE_SEAL_KEY` and failed. Earlier selections did not include the file. Caused by this delivery. | Medium | CI-11 / EV-26 | Fixed: key added to the test environment; 221 passed. |
| ACH-24 | The outlined revoke button may lose its box in desktop Outlook, and no light color scheme is forced for dark-mode clients. Inferred, not tested in real clients. | Low | RF-18 | Open, not blocking. |
| ACH-25 | A display name containing a pattern like `{{x}}` makes the e-mail renderer fail. The renderer behavior predates this delivery; the new messages inherit it. Whether sign-up rejects such names was not checked. | Low, pre-existing | RF-18 | Open; follow-up task suggested. |
| ACH-26 | Coverage removed with ACH-13. Restored on user request (EV-33): the Mentor receives no verified results or correction texts, and no questions while diagnosing or for an unreleased activity; a cancelled request finishes its account lock work, also when cancelled repeatedly; no extra trusted origin in production or for a public host. Still without a test: question descriptions other than ordering, hidden results other than a verified ordering, the not-found or conflict path of the activity read, addable skill facts, a lock work error after cancellation, action request negations and questions, the Langfuse eval publisher, activity lists without IDs, hint and screen question routing, product name, accents and the action label validator. The moved workbook cases use a fake export provider. | Medium, remaining gaps | EV-33 | Security and privacy items restored; the rest accepted with the user decision. |
| ACH-27 | `_wait_for_completion` called itself on each redelivered cancellation; behind the HTTP middlewares a cancelled request spun and nested deeply while the lock work lasted. | Medium, pre-existing | EV-34 | Resolved on user request: the wait is a loop under a shielded cancel scope. `anyio` is now a declared server dependency. No repository test covers repeated direct cancellation of the task. |
| ACH-28 | Cancelling while the account activity scope was exiting left the executor shutdown to block the event loop until the exit ended, and dropped an exit error. | Low to medium, pre-existing | EV-35 | Resolved on user request: both exits wait like the entry does. |

Changes needed beyond the Spec file tree, all in contract:

- `IssuePendingConfirmationContextUseCase` and the token entity issue a handle for an awaiting-guardian account.
- `SqlalchemyCommunicationActivityProvider` also admits awaiting-guardian accounts.
- `use-confirm-email-page.ts` handles the `awaiting-guardian` result.
- Three telemetry allowlists register the new purge job.
- `SHIFU_CLOSURE_NOTICE_SEAL_KEY` added to CI workflows, IaC, the staging secrets script, dev fixtures and test setup.
- Guardian-authorization links are removed after their cancellation events when a consent expires.

# Lessons Learned

| Lesson | Supporting finding / evidence | Documentation action or disposition |
| --- | --- | --- |
| An identifier handed to another application must satisfy that application's format. Mocked and single-app tests did not catch an invalid UUID. | ACH-08, EV-16 | Controller tests now assert version and variant; no rule change. |
| A post-commit message that carries the only copy of a secret needs its own durable retry; broker retries start only after the message is accepted. | ACH-04 | Contracted in Spec revision 2. |
| A row deleted on delivery cannot also be the marker that prevents a second send. | ACH-16 | Pending the user decision. |

# Handoff

| Field | Detail |
| --- | --- |
| Candidate | `feat/shifu-137` from `cf11f1ec`, 2026-12-03 |
| Completed | RF-01..RF-19, CA-01..CA-29; CI-01..CI-12; VM-01 |
| Unfinished | Current-head CI and review conversations |
| Uncommitted work | None |
| Active processes | None |
| Local environment changes | Local development database upgraded to `cdf474490f83`; seal key in ignored `apps/server/.env.local`; Playwright Chromium installed. Revoked accounts from EV-23 remain anonymized; accounts from the Playwright suites remain |
| Blockers | A required check of the pull request fails on web new-code coverage; the check itself is its record |
| Next action | Confirm the coverage gate on the current head, then wait for review |

# Delivery

| RP/JN | RF / CA coverage | Accepted evidence | Disposition and limitations |
| --- | --- | --- | --- |
| Identity RP-13; JN-13 | RF-01..RF-05 / CA-01..CA-05 | EV-17, EV-18, EV-16 | implemented (server scope) |
| Identity RP-14; JN-15, JN-16 | RF-06..RF-17 / CA-06..CA-25, CA-29 | EV-17..EV-19, EV-23 | implemented (server scope); ACH-16 |
| Communication RP-02, RP-05, RP-07 | RF-18 / CA-26 | EV-17, EV-19, EV-10 | RP-02, RP-07 implemented for the three new types; RP-05 partial for the closure notice (ACH-16); PRD not changed |
| Web (BFF and sign-up) | RF-19 / CA-27, CA-28 | EV-09, EV-16 | implemented; guardian screens deferred to SHIFU-134 |

| Field | Result |
| --- | --- |
| Publication | https://github.com/CtrI-Alt-Del/shifu/pull/69, branch `feat/shifu-137`, commits `5e22d35b`, `ff8b17c4`, `dfc7c0d4`, `69b3389d`, `b239c181`; current-head CI and review pending |
| Source verification | Identity PRD 83001345 v9 and Communication PRD 86114306 v5, versions reconfirmed on 2026-12-03 |
| Documentation Alignment | `documentation/modules.md` Communication paragraph updated; PRDs unchanged by implementation; deletion Spec contract reused and its tests pass; SHIFU-137 web scope widened with minimal BFF support by user decision |
| Revision History | Revision 2 approved by the user on 2026-12-02 (ACH-01..ACH-04, CA-29). Revision 3, approved on 2026-12-02, records ACH-16; no code, schema or checker change, so results are retained. Identity PRD v9 and Communication PRD v5 unchanged |
| Limitations | Rollout: the staging server will not start until `SHIFU_CLOSURE_NOTICE_SEAL_KEY` is added to the existing secret by hand; the populate script does not edit a filled secret without replacing every value. No quantitative complexity tool |
