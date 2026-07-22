# Operating model

## Objective

Manage Akamai configuration with the same controls used for application code: version control, peer review, deterministic builds, automated tests, approvals, and an auditable promotion path.

The model deliberately separates two concerns:

- **Property configuration:** rules, hostnames, origin behavior, CP-code references, and other desired state.
- **Activation:** promotion of a specific property version to the Akamai staging or production network.

## Terminology

The word “staging” can refer to two different things:

| Term | Meaning |
| --- | --- |
| `staging-pulumi` | A separate Akamai property used as the test configuration. |
| Akamai `STAGING` | Akamai’s staging network, used to validate a particular property version. |
| `prod-pulumi` | The Akamai property intended for customer traffic. |
| Akamai `PRODUCTION` | Akamai’s live production network. |

Both `staging-pulumi` and `prod-pulumi` should be activated on Akamai `STAGING` during the workflow. Only the approved version of `prod-pulumi` is activated on Akamai `PRODUCTION`.

## Ownership boundaries

Use one Pulumi stack per property:

| Stack | Owned property | Responsibility |
| --- | --- | --- |
| `test` | `staging-pulumi` | Test property configuration and Akamai staging activation. |
| `prod` | `prod-pulumi` | Production property configuration and Akamai staging activation. |
| `prod-activation` | No property ownership | Optional high-control stack that activates an explicit `prod-pulumi` version on production. |

The optional activation stack is recommended when production approvals, credentials, or operators must be separated from property modification.

## Source of truth

The source of truth consists of:

1. Shared rule templates in Git.
2. Environment configuration files in Git.
3. An allowlist describing permitted environment differences.
4. Pulumi code declaring the property and staging activation.
5. A promotion manifest recording the tested candidate.

A live Akamai property is an observed deployment target, not the source used to build the next production candidate.

## Resource ownership

Decide explicitly whether Pulumi owns or only references each resource:

| Resource | Recommended treatment |
| --- | --- |
| Property | Import existing properties or create new ones; keep production protected. |
| Rule tree | Fully managed from committed source. |
| Property hostnames | Fully managed after certificate and domain-validation prerequisites are understood. |
| Edge hostname | Import or create; never assume a string alone creates the Akamai object. |
| CP code | Import or create; use separate test and production CP codes where reporting requires it. |
| Custom behavior | External account-level dependency created by Akamai; validate and reference its ID. |
| Custom override | External account-level dependency; validate separately because it executes after the rule tree. |
| DNS | Manage in the authoritative DNS platform, with a separate cutover approval if needed. |
| Production activation | Separate approval and explicit version number. |

## State and protection

Imported resources are protected from deletion by default. Protection should remain enabled for production properties. It blocks deletion and replacement, not normal in-place updates.

The first acceptance criterion after adoption is a zero-change preview:

```bash
pulumi preview --stack prod --diff
```

Do not begin feature work until the Pulumi program matches the imported property without proposing a change.

## What this model avoids

- Copying a live test rule tree into production at deployment time.
- Promoting `latest_version` without knowing which version was tested.
- Maintaining unrelated test and production rule files by hand.
- Replacing every CP-code behavior with a recursive global mutation.
- Automatically acknowledging all rule warnings.
- Treating account-specific custom behavior IDs as globally portable.
- Allowing manual Property Manager changes to become invisible drift.
