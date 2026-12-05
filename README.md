# Reproducibility Package — Repository-Disjoint Evaluation of a LOC Heuristic and Gemini for Java Long Method Detection
Status: COMPLETE — final audited Phase 7 outputs included (29 Nov 2026). Public release deposited on Zenodo — DOI: [10.5281/zenodo.24652184](https://doi.org/10.5281/zenodo.24652184) (Issue 8 fix).

Contents
- PHASE7_PROTOCOL_FROZEN.md — preregistered Phase 7 protocol incl. Amendments V1.1/V1.2 (all dated, pre-analysis).
- Phase7_Kaggle_Notebook.ipynb — self-contained Kaggle notebook (embedded MLCQ audit bundle, SHA-256 f30f0b36d825be8f42230a07b25bd31717dcc02bf7109d06f4704df9df3a3e5d): cohort build + freeze, checkpointed LLM runs, analysis, export.
- irr_analysis.py — reviewer-agreement / Fleiss-style kappa analysis from aggregated MLCQ vote counts (Issue 6).
- score_predictions.py — recompute headline metrics from exported CSVs with no API calls.
- Final audited outputs (added 29 Nov 2026, Phase 7 complete, 1,039/1,039 tasks): PHASE7_PREDICTIONS.csv, METRICS_SUMMARY.csv, PAIRED_VS_LOC.csv, CLUSTER_BOOTSTRAP.csv, FROZEN_POLICY.json, POLICY_TEST_RESULT.json, STABILITY.json, ROW_LEVEL_AUDIT.csv.

Pinned environment (recorded at run time)
- Gemini: models gemini-3.5-flash-lite / gemini-3.5-flash via generateContent REST; generationConfig temperature=0, topP=1, responseMimeType=application/json, maxOutputTokens=1024.
- PMD 6.55.0 (final 6.x; PMD 7 removed the ExcessiveMethodLength rule), rule category/java/design.xml/ExcessiveMethodLength, all default properties (minimum=100), Java 17 runtime.
- tree-sitter >=0.22,<1 + tree-sitter-java (Kaggle runtime); Python 3.11, pandas, scikit-learn (GroupShuffleSplit, seed 20261101).
- API keys are never stored in this package.
