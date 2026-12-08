## Summary

<!-- What changed and why? -->

## Validation

<!-- Commands, results, and known limits. -->

## PR shepherding

- **Scope and risk:** Classify the actual diff, not its label. Record any PR-specific
  exception and its scope. Batch diagnosis and preparation by blocker, not approval
  or merge. Qualify and merge PRs one at a time against the current target-branch tip.
- **Evidence:** Record the repository, PR number, selected merge method, exact PR-head
  SHA, and actual current base-tip SHA. Record full PR-range GitHub signature
  verification when required. Tie check results to the exact head and trusted check
  app when one is pinned. Distinguish passed, pending, failed, and skipped; pending
  or skipped is not proof of a pass.
- **Native auto-merge:** A verified, low-risk docs-only PR is only a candidate.
  Patrick must explicitly approve native auto-merge for that named repository and
  PR with the selected merge method and exact current head and base. GitHub must
  enforce every essential gate for the approved scope. External results may inform
  human review but cannot stand in for a gate GitHub does not enforce. If approval
  or enforcement is missing, do not enroll the PR.
- **Human review:** Docs changing commands, permissions, or credentials require
  appropriate human review before eligibility is considered. Behavior changes
  require independent review and the owner's explicit merge decision; never enroll
  them in native auto-merge.
- **Before and after:** Immediately before enrollment or manual merge, recheck the
  repository, PR, method, head, and actual current base. If the head or base moved,
  stop and requalify; renew any approval pinned to the old revisions. Verify the
  landed commit afterward. Never bypass protections.
