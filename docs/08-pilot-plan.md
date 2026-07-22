# Low-risk pilot plan

## Purpose

Prove the complete operating model with a reversible change before migrating larger caching, origin, hostname, CP-code, or custom-behavior updates.

## Pilot change

Add a diagnostic response header to a narrow test path, for example:

```text
X-Akamai-IaC-Pilot: <approved-commit>
```

The exact header name and path should be reviewed for security and operational suitability. The pilot should not alter routing, caching, authentication, or customer-visible content.

## Preconditions

- `staging-pulumi` and `prod-pulumi` are selected.
- Both are imported or declared in separate stacks.
- Both produce a zero-change preview.
- Existing rules and dependencies are committed.
- Test and production environment mappings exist.
- Allowed differences are reviewed.
- Regression and smoke-test owners are named.
- Production approver and rollback owner are named.

## Execution

### Phase 1: Baseline

1. Run drift checks.
2. Record active property versions.
3. Record template and rendered checksums.
4. Confirm rollback versions.

### Phase 2: Test property

1. Add the diagnostic-header rule in Git.
2. Open a pull request.
3. Build and validate both environments.
4. Preview the test stack.
5. Merge and deploy `staging-pulumi`.
6. Activate on Akamai staging.
7. Verify the header on the intended path and absence elsewhere.
8. Run the agreed regression suite.

### Phase 3: Production property staging

1. Create the promotion manifest.
2. Approve the tested commit.
3. Rebuild production from the same commit.
4. Verify only allowlisted values differ.
5. Preview and apply `prod-pulumi`.
6. Activate the candidate on Akamai staging.
7. Verify the diagnostic header and critical paths.

### Phase 4: Production activation

1. Approve the explicit production candidate version.
2. Activate it on production.
3. Verify the header using the intended hostname and path.
4. Monitor agreed health signals.

### Phase 5: Removal

Remove the diagnostic header through the same workflow. This validates that routine cleanup and rollback-like actions are equally controlled.

## Success criteria

- Both stacks begin and end with clean previews.
- No replacement or deletion is proposed.
- The same rule-template checksum is used in test and production.
- All environment and rendered-rule differences are allowlisted.
- Regression and production-property tests pass.
- Production is tied to an explicit tested version.
- The prior active version is recorded and recoverable.
- The header is removed through Git and Pulumi.
- No manual copy-and-paste is required.

## Exit decision

After the pilot, decide whether to:

1. Adopt the workflow as-is.
2. Adjust environment mappings or approval gates.
3. Add more automated tests.
4. Expand to additional properties.
5. Pause until account or custom-behavior dependencies are resolved.
