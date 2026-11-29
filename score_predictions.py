#!/usr/bin/env python3
"""Offline scoring: recompute headline metrics from a Phase 7 results export
(ACCEPTED_MANIFEST.csv + PHASE7_PREDICTIONS.csv) WITHOUT any API calls.
Usage: python3 score_predictions.py <folder-with-csvs>"""
import sys, pathlib
import pandas as pd, numpy as np

folder = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
man = pd.read_csv(folder / 'ACCEPTED_MANIFEST.csv')
pred = pd.read_csv(folder / 'PHASE7_PREDICTIONS.csv')
ok = pred[pred.ok.astype(str).str.lower() == 'true'].drop_duplicates(
    ['sample_id', 'config', 'repeat_no'], keep='last')
piv = ok.pivot_table(index='sample_id', columns='config', values='prediction', aggfunc='last')
m = man.join(piv, on='sample_id')

def metrics(y, p):
    y = np.asarray(y, int); p = np.asarray(p, int)
    tp = int(((y == 1) & (p == 1)).sum()); fp = int(((y == 0) & (p == 1)).sum())
    tn = int(((y == 0) & (p == 0)).sum()); fn = int(((y == 1) & (p == 0)).sum())
    pr = tp / (tp + fp) if tp + fp else 0.0; rc = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * pr * rc / (pr + rc) if pr + rc else 0.0
    return f'TP={tp} FP={fp} TN={tn} FN={fn}  P={pr:.3f} R={rc:.3f} F1={f1:.3f}'

for split in ('validation', 'test'):
    s = m[m.split == split]
    print(f'[{split}] n={len(s)} positives={int(s.label.sum())}')
    print('  LOC25      ', metrics(s.label, s.loc25_nonblank_pred))
    for cfg in ('A', 'B', 'C'):
        if cfg in s and s[cfg].notna().all():
            print(f'  Config {cfg}   ', metrics(s.label, s[cfg]))
        else:
            print(f'  Config {cfg}    (incomplete coverage)')
