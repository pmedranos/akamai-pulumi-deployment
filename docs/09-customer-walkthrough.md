# Customer walkthrough: 10–15 minutes

This repository can be presented directly from GitHub or another Markdown viewer. Keep the conversation focused on risk control and promotion; use the detailed pages only for follow-up questions.

## 1. Open with the objective — 1 minute

Show the opening section of the [README](../README.md).

Suggested message:

> The goal is not to change how Akamai serves traffic. The goal is to make configuration changes repeatable, reviewable, tested, and auditable before they reach production.

## 2. Explain the path — 3 minutes

Show the horizontal workflow in the [README](../README.md).

Emphasize:

- Git is the source of truth.
- `staging-pulumi` and `prod-pulumi` are separate properties.
- Both properties are tested on Akamai staging.
- Production uses an explicit tested version.
- A failed gate sends the change back to Git.

Clarify that `staging-pulumi` is a property while Akamai `STAGING` is a network.

## 3. Explain what changes between environments — 3 minutes

Show [Environments and allowed differences](02-environments-and-allowed-differences.md).

The key message:

> We promote the same tested policy, not identical raw JSON. Environment-specific identities are mapped deliberately, and every permitted difference is documented.

Call out examples:

- Property and edge hostnames.
- Origins.
- CP codes.
- Certificates.
- Activation contacts.
- Custom behavior IDs when accounts differ.

## 4. Explain the safety gates — 2–3 minutes

Show the pull-request and production portions of [CI/CD and drift](07-ci-cd-and-drift.md).

Summarize the controls:

1. Preview prevents accidental destructive changes.
2. Regression testing validates the isolated property.
3. Semantic comparison constrains environment differences.
4. Named approval identifies the exact candidate.
5. Production activates an explicit version.
6. Monitoring and rollback ownership are assigned.

## 5. Propose the pilot — 2 minutes

Show [Low-risk pilot plan](08-pilot-plan.md).

Suggested close:

> We propose proving the workflow with a diagnostic response header. It exercises import, preview, testing, promotion, production staging, activation, monitoring, and removal without changing traffic routing or caching policy.

Ask for agreement on:

- Pilot properties.
- Test owner.
- Production approver.
- Rollback owner.
- Success criteria.

## Questions to expect

### Why not copy the test property after testing?

Because the live property may contain a manual change or untested draft. Rebuilding from the approved commit preserves traceability and prevents test-specific values from leaking into production.

### Are test and production identical?

Their policy is shared. Environment identities such as hostnames, origins, CP codes, certificates, and some account-level IDs are intentionally different and allowlisted.

### How are custom behaviors handled?

Akamai provisions the custom metadata object. The pipeline validates that the expected active ID exists in the target account and places its reference in the same rule location.

### What happens if a production test fails?

Production activation does not occur. The candidate returns to Git for correction.

### What is the rollback plan?

The prior active version is recorded before activation and remains the explicit recovery target. Monitoring and rollback decision ownership are assigned in advance.
