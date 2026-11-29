# Phase 7 Protocol — FROZEN (Supervisor Decision)
**Frozen:** 1 November 2026, before any Phase 7 API call. Any change after first inference must be logged as an amendment with date and reason.
**Purpose:** One single new experiment that addresses supervisor Issues 2, 3, 4, 5, 7 confirmatory-style. Everything else is fixed offline/by rewriting.

## Locked supervisor decisions (not open for re-discussion)
1. **Phase 6 is NOT resumed.** Its 672-method cohort stays an exploratory audit (only 29 positives, 625/672 single-review; finishing its 926 remaining calls cannot fix Issues 2/3/6).
2. **SonarQube is dropped.** PMD only, with written justification (SonarQube java:S138 needs a full project build environment; MLCQ snippets are method-level, so a Sonar run would not be reproducible). PMD runs with its **default** ExcessiveMethodLength configuration — no tuning on any test data.
3. **The hybrid is NOT required to succeed.** The intervention policy is selected on validation by a preregistered rule (below) and reported either way. If validation again selects LOC-only, that is the final result. No retuning on test, no extra phases after this.
4. **No new human annotation.** Issue 6 is answered with reviewer-agreement statistics from MLCQ raw annotations + unanimous/disputed sensitivity analyses.
5. **Stratified cohort + prevalence reweighting**, not a natural-prevalence sample (a natural sample would need ~900 methods for ~100 positives = unaffordable API volume). Both raw and 11.4%-prevalence-adjusted metrics are reported, so the bias is corrected analytically and disclosed.
6. **Paper framing:** negative-result empirical study. Contribution = paired incremental-utility audit + multi-configuration stability + prevalence sensitivity, NOT a new detector.

## Amendment V1.1 — 1 November 2026 (pre-inference, before any Phase 7 API call)
Pool audit run against the actual MLCQ audit table (2,430 IDs) after excluding all 1,069 previously used sample IDs (Phases 1, 2, 4/5 candidates, Phase 6 candidates) and the 6 tie rows: **only 1,355 methods remain, containing just 70 positives — all of them multi-review — and 1,285 negatives, of which only 52 are multi-review.** The original targets (validation 40P + test 80P = 120 positives) are therefore mathematically impossible without reusing contaminated samples; pool exhaustion of multi-review positives in MLCQ is itself a documented finding. Revised, still pre-inference targets:
- **Candidates: 300** = all 70 remaining positives + 230 negatives (all 52 multi-review negatives first, then single-review negatives in seeded shuffled order).
- Repository-group split targeting test ≈ 62% of candidates; expected accepted ≈ 275 total, test ≈ 170.
- **Power gate revised:** proceed and report if accepted test ≥ 150 AND test positives ≥ 35 (expected ≈ 38–40); the achieved counts are recorded in the freeze file either way.
- Negatives will necessarily be mostly single-review while positives are all multi-review; this review-count confounding is disclosed, and a **multi-review-only subset analysis** (reviews ≥ 2) is added to the analysis plan as a pre-specified sensitivity.
- A pre-specified secondary pooled sensitivity (Phase 7 test + Phase 5 test, n ≈ 246, repository-disjoint from each other) may be reported for Config A vs LOC, clearly labelled secondary.

## Cohort (built and frozen before inference)
- Source: MLCQ v1.1 non-tied majority labels (same label rule as before: severity none=0, minor/major/critical=1; ties excluded — frozen, not changed).
- Exclusions: every sample ID used in Phases 2–6; test repositories disjoint from Phase 4/5 test repositories and from Phase 7 validation repositories (GroupShuffleSplit by repository).
- Size: **300 candidates** (see Amendment V1.1 for the revised split/gate): all 70 remaining positives + 230 negatives, repository-group split with test ≈ 62%.
- **Power gate (as amended):** accepted test ≥ 150 AND test positives ≥ 35; achieved counts recorded in the freeze file — the label rule is never lowered to compensate.
- Record per method: reviews count, positive/negative votes, agreement, repository, commit, path, lines, SHA-256 of snippet AND full original file (full files are saved — needed for the offline PMD run).
- Freeze outputs before any API call: `COHORT_FREEZE.json`, candidate identifiers CSV, verification manifest (same formats as Phase 6).

## LLM configurations (Issue 4: multiple models × prompts × repeats)
All calls: `responseMimeType=application/json`, `maxOutputTokens=1024`, **`temperature=0`, `topP=1` set explicitly** (fixes the "provider defaults" reproducibility gap), model ID, prompt version, tokens, latency, timestamp logged per call. Checkpoint/resume with pacing (delay + exponential backoff on 429) so a rate limit pauses instead of killing the run; each Kaggle session targets ≤ ~450 calls.
- **Config A (primary):** gemini-3.5-flash-lite + original prompt `v2_long_method_code_only_20261027` — 1 run on all 300, **plus 2 extra repeats on the 200 test methods only** (stability: repeat agreement rate + per-method flip count).
- **Config B (prompt ablation):** gemini-3.5-flash-lite + rubric prompt `v1_long_method_explicit_rubric_frozen_20261028` — 1 run on all 300.
- **Config C (model ablation):** gemini-3.5-flash + original prompt — 1 run on all 300.
- **Total call budget: 300×3 + 400 = 1,300 calls max.** Hard cap; no additional configs after seeing results.

## Baselines (offline, no Kaggle)
- LOC nonblank threshold **τ = 25 frozen** from Phase 4/5 (not re-tuned). A Phase-7-validation-only threshold check is reported as sensitivity, not used for the headline test numbers.
- **PMD** (version pinned at run time, recorded): default `ExcessiveMethodLength` rule on the saved full files; a method counts as PMD-positive if a violation's line range overlaps the annotated method interval. Mapping script and rule output archived.

## Hybrid / intervention (Issue 7)
- Budget 30% per split, ranking |nonblank LOC − 25| then sample ID (same as before, frozen).
- Policies: loc_only, replace, veto, rescue. Selection on **validation F1 with a preregistered utility tie-break**: ties → the policy with fewer prediction changes wins; further ties → loc_only. Chosen policy written to `FROZEN_POLICY.json` before test application.

## Analysis plan (all specified now, not after results)
- Per config: precision, recall, F1, specificity, balanced accuracy, MCC on test; raw **and** prevalence-adjusted (11.4%) precision/F1.
- Paired: prediction overlap tables vs LOC, exact McNemar, repository-cluster bootstrap (5,000) for F1 differences.
- Stability (Config A repeats): pairwise agreement %, methods with any flip, F1 range across repeats.
- Label reliability (Issue 6): agreement distribution for the new cohort + Phase 4/5 cohort, unanimous-only and disputed-only F1 for LOC and Config A, review-count strata — labelled confirmatory for Phase 7 cohort, descriptive for old cohorts.
- Exploratory (appendix only, Issue 9): length-group breakdown, Phase 6 audit recap. Nothing exploratory may appear in abstract/conclusions as confirmatory evidence.

## Reproducibility package (Issue 8)
GitHub repository (code, notebooks, protocol, manifests, predictions, PMD outputs, scoring script) + Zenodo DOI minted from the GitHub release. Exact versions recorded: tree-sitter, PMD, Python packages, model IDs, full generation config. API key never in the archive.

## Amendment V1.2 — 1 November 2026 (post-freeze, pre-analysis; no test performance inspected)
Session 1 completed on Kaggle: candidate digest matches the locally computed digest exactly (`09ac888f…`), freeze accepted **247 methods (validation 98/21P, test 149/32P)**, repo overlap 0. The V1.1 power gate (test ≥ 150, positives ≥ 35) is **narrowly missed (149 and 32)**. Cause is documented retrieval attrition, not selection: of 300 candidates, 53 failed retrieval (41 HTTP 404, 11 files > 2 MB, 1 unverified encoding) and **zero** failed the AST check; positive attrition was 17/70 (24%) vs negative 36/230 (16%). No recovery is possible inside the frozen rules — all 70 remaining MLCQ positives were already candidates, and 404/oversize/encoding failures are terminal. **Decision: proceed with the frozen 247-method cohort as-is.** The gate miss and the class-differential attrition are disclosed in the paper; the pre-specified pooled sensitivity (Phase 7 test 149 + Phase 5 test 86 = 235 methods) is retained. Session 1 LLM progress: 400/400 calls valid, SHA-matched, no errors, stopped cleanly at the session cap (Config A complete; B 153/247; C and A-repeats pending; 639 tasks remain).

## Stopping rule
After Phase 7 analysis and the rewrite, the paper is final. Remaining known limitations (SonarQube absent, single-dataset, stratified prevalence) are stated in Threats to Validity — they are disclosed, not chased with more experiments.
