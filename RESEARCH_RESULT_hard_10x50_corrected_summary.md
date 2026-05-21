# Corrected Hard 10x50 Result Summary

After relaxing validation to allow +inf priorities for exact-fit bins, the two formerly blank runs were reprocessed successfully.

Corrected interpretation:

- 10/10 runs completed.
- 10/10 runs found Best Fit-level behavior.
- 10/10 runs beat First Fit on validation.
- 10/10 runs beat the seed on train and validation.
- Best train score: -5.25.
- Best validation score: -6.375.
- Seed train score: -8.875.
- Seed validation score: -11.5.
- First Fit validation score: -7.375.
- Best Fit validation score: -6.375.
- FunSearch best validation score: -6.375.

Important note:
Two successful runs used +inf priorities for exact-fit bins, e.g. -log(0) or 1/0. This is behaviorally valid for bin packing because exact-fit bins should receive highest priority.
