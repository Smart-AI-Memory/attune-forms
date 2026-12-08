## Summary

<!-- What changed and why? -->

## Validation

<!-- Commands, results, and known limits. -->

## PR shepherding

Record the actual diff and its risk, exact head and base, merge method, required checks and
evidence, review decision, and any PR-specific exception or scope. Batch diagnosis and
preparation by blocker, but qualify and merge serially against actual `main`. Recheck after
either revision changes; a stale result is not readiness. Record full PR-range GitHub
signature verification when required. Tie checks to the exact head and expected check
app when pinned; distinguish pending, failed, skipped, and passed.

Classify the diff, not its label. Named, verified, low-risk documentation-only PRs may
use native auto-merge only when GitHub enforces every essential gate. Documentation
changing commands, permissions, or credentials needs appropriate human review.
Behavior changes require independent review and the owner’s explicit decision; never
use native auto-merge for them. Before acting, recheck the pinned repository, PR,
method, head, and base; after merging, verify the landed commit. Never bypass protections.
