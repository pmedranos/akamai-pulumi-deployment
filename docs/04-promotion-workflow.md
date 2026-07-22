# Promotion workflow

This procedure moves a change from Git through `staging-pulumi` and into an exact version of `prod-pulumi`.

## End-to-end flow

```mermaid
flowchart TD
    A[Create pull request] --> B[Build test and production rules]
    B --> C[Validate schema and dependencies]
    C --> D[Compare environments with allowlist]
    D --> E[Pulumi preview test]
    E --> F{Safe preview?}
    F -->|No| A
    F -->|Yes| G[Pulumi up test]
    G --> H[Activate staging-pulumi on Akamai STAGING]
    H --> I[Run regression suite]
    I --> J{Tests pass?}
    J -->|No| A
    J -->|Yes| K[Create promotion manifest]
    K --> L[Approve candidate]
    L --> M[Pulumi preview prod]
    M --> N{Only expected changes?}
    N -->|No| A
    N -->|Yes| O[Pulumi up prod]
    O --> P[Activate prod-pulumi on Akamai STAGING]
    P --> Q[Run production-property tests]
    Q --> R{Production approval?}
    R -->|No| A
    R -->|Yes| S[Activate explicit version on PRODUCTION]
    S --> T[Monitor and retain rollback]
```

## Pull-request stage

1. Modify the shared rule template or environment configuration.
2. Render both environments.
3. Fail if any placeholder is unresolved.
4. Verify the template checksum is shared.
5. Compare environment configuration against the allowlist.
6. Compare rendered rules against the rule-path allowlist.
7. Validate custom behavior and override dependencies.
8. Run unit tests for transformations.
9. Run `pulumi preview --stack test --diff --refresh`.
10. Block replacements, deletions, unexpected rule-format changes, and production activation.

## Deploy the test property

After merge:

```bash
pulumi up --stack test
```

The test stack should:

- Create or update a `staging-pulumi` version.
- Activate that version on Akamai `STAGING`.
- Export the property ID, version, rule checksum, and activation status.

Run the regression suite described in [Testing, monitoring, and rollback](06-testing-monitoring-and-rollback.md).

## Create the promotion manifest

When tests pass, record:

- Git commit.
- Template checksum.
- Test rendered checksum.
- Test property ID and version.
- Rule format.
- Dependency inventory and custom behavior status.
- Test run identifier and result.
- Reviewer and approval.

The manifest is the immutable handoff from testing to production preparation.

## Prepare the production candidate

Check out the exact approved commit and rebuild:

```bash
git checkout <approved-commit>
python examples/reference-project/rulebuilder.py --environment prod
python examples/reference-project/compare_environments.py
```

Then preview:

```bash
pulumi preview --stack prod --diff --refresh
```

The expected plan is an in-place property update producing a new version and an Akamai staging activation. Stop on any replacement or deletion.

## Test the production property

Apply the production-property update:

```bash
pulumi up --stack prod
```

This must activate `prod-pulumi` on Akamai `STAGING`, not production. Run critical-path tests again because the production property has different identities, hostnames, certificates, CP codes, origins, and possibly account-level dependency IDs.

Record the resulting production candidate version and rendered checksum.

## Activate production

Production approval must name an explicit version:

```text
propertyId: prp_222222
approvedVersion: 42
rulesSha256: 57ba29...
ticketId: CHG-12345
```

The activation step verifies that the version, checksum, test result, and approval still match. It then activates version `42`; it does not look up `latest_version` again.

For stronger separation, run production activation from a dedicated Pulumi project and credentials that cannot modify the property.

## After activation

1. Monitor origin errors, cache behavior, status codes, latency, and business-critical transactions.
2. Confirm the expected version is active.
3. Record the activation ID and completion time.
4. Keep the prior active version as the rollback target.
5. Close the change only after the observation period completes.
