#!/usr/bin/env python3
"""Issue 6 offline fix: reviewer-agreement / inter-rater reliability analysis from
aggregated MLCQ vote counts (positive_votes/negative_votes/reviews per method).
Computes per cohort: n, review-count distribution, mean pairwise agreement,
unanimous rate, and a Fleiss-style kappa generalized to varying numbers of raters
per item (uses per-item category counts; raters treated as a random draw from the
reviewer pool -- the standard assumption when rater identity is unavailable).
Also: unanimous-vs-disputed sensitivity on the Phase 5 test set (independent
recomputation from the diagnostics CSV)."""
import pandas as pd, numpy as np, json, pathlib

BASE = pathlib.Path.home() / 'workspace/long-method-paper/offline_fixes'

def fleiss_generalized(df):
    df = df[df.reviews >= 2].copy()
    n_items = len(df)
    if n_items == 0:
        return {}
    # per-item agreement (probability two random raters of the item agree)
    def p_i(r):
        n = r.reviews
        return (r.positive_votes * (r.positive_votes - 1) + r.negative_votes * (r.negative_votes - 1)) / (n * (n - 1))
    P_bar = float(df.apply(p_i, axis=1).mean())
    p_pos = float(df.positive_votes.sum() / df.reviews.sum())
    p_neg = 1 - p_pos
    P_e = p_pos ** 2 + p_neg ** 2
    kappa = (P_bar - P_e) / (1 - P_e) if P_e < 1 else float('nan')
    return {'n_items_ge2_reviews': int(n_items),
            'mean_pairwise_agreement': round(P_bar, 4),
            'unanimous_rate': round(float((df.positive_votes == 0).mean() + (df.negative_votes == 0).mean() - 0) if False else float(((df.positive_votes == 0) | (df.negative_votes == 0)).mean()), 4),
            'chance_agreement_Pe': round(float(P_e), 4),
            'fleiss_style_kappa': round(float(kappa), 4),
            'positive_share_of_votes': round(p_pos, 4)}

out = {}
# 1) Full MLCQ Long Method inventory (aggregated audit embedded in Phase 4/7 bundles)
audit = pd.read_csv('/home/hatch/workspace/long-method-paper/offline_fixes/data/audit.csv')
audit = audit[audit.positive_votes != audit.negative_votes]
out['MLCQ_full_non_tied'] = fleiss_generalized(audit)
out['MLCQ_full_non_tied']['n_items_total'] = int(len(audit))
out['MLCQ_full_non_tied']['review_count_dist'] = {int(k): int(v) for k, v in audit.reviews.value_counts().sort_index().items()}
out['MLCQ_multi_review_only'] = fleiss_generalized(audit[audit.reviews >= 2])
# 2) Phase 4/5 cohort (165 candidates -> 152 accepted; manifest carries all 165 with votes)
p45 = pd.read_csv('/home/hatch/workspace/long-method-paper/offline_fixes/data/phase45_manifest.csv')
out['Phase4_candidates_165'] = fleiss_generalized(p45)
acc45 = p45[p45.ast_check == 'AST_PASSED_STRUCTURALLY'] if 'ast_check' in p45 else p45
out['Phase5_accepted_152'] = fleiss_generalized(acc45)
# 3) Phase 7 accepted cohort (247)
p7 = pd.read_csv(pathlib.Path.home() / 'workspace/long-method-paper/phase7_session1/ACCEPTED_MANIFEST.csv')
out['Phase7_accepted_247'] = fleiss_generalized(p7)
out['Phase7_accepted_247']['review_count_dist'] = {int(k): int(v) for k, v in p7.reviews.value_counts().sort_index().items()}
out['Phase7_validation'] = fleiss_generalized(p7[p7.split == 'validation'])
out['Phase7_test'] = fleiss_generalized(p7[p7.split == 'test'])

# 4) Phase 5 test sensitivity: unanimous vs disputed (independent recomputation)
diag = pd.read_csv('/home/hatch/workspace/long-method-paper/offline_fixes/data/phase5_diagnostics.csv')
def mf1(d, col):
    y = d.label.astype(int); p = d[col].astype(int)
    tp = int(((y == 1) & (p == 1)).sum()); fp = int(((y == 0) & (p == 1)).sum())
    fn = int(((y == 1) & (p == 0)).sum())
    prec = tp / (tp + fp) if tp + fp else 0.0; rec = tp / (tp + fn) if tp + fn else 0.0
    return round(2 * prec * rec / (prec + rec), 4) if prec + rec else 0.0
sens = {}
for name, sub in [('all_86', diag), ('unanimous', diag[diag.reviewer_agreement == 1.0]),
                  ('disputed', diag[diag.reviewer_agreement < 1.0]),
                  ('two_reviews_only', diag[diag.review_count == 2]),
                  ('three_plus_reviews', diag[diag.review_count >= 3])]:
    sens[name] = {'n': int(len(sub)), 'positives': int(sub.label.sum()),
                  'LOC_f1': mf1(sub, 'LOC_prediction'), 'Gemini_f1': mf1(sub, 'LLM_prediction')}
out['Phase5_test_sensitivity'] = sens

(BASE / 'IRR_RESULTS.json').write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
