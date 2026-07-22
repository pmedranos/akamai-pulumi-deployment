# Akamai as Code with Pulumi

This repository describes a controlled operating model for managing Akamai Property Manager configurations with Pulumi.

The model uses two isolated Akamai properties:

- `staging-pulumi` for integration and regression testing.
- `prod-pulumi` for the production candidate and live activation.

Both properties consume the same rule template and Git commit. Promotion does not copy the live rule tree from the test property. It rebuilds the production candidate from the approved source and changes only explicitly allowlisted environment values.

## The operating model

```mermaid
flowchart LR
    A[Change rules in Git] --> B[Preview test stack]
    B --> C[Deploy staging-pulumi]
    C --> D[Regression tests]
    D --> E{Approved?}
    E -->|No| A
    E -->|Yes| F[Record commit and checksums]
    F --> G[Render production values]
    G --> H[Preview prod stack]
    H --> I[Stage prod-pulumi]
    I --> J[Production-property tests]
    J --> K{Production approval?}
    K -->|No| A
    K -->|Yes| L[Activate exact version]
    L --> M[Monitor and retain rollback]
```

## Why this model

The approach provides:

- **Isolation:** test and production properties have separate Pulumi state and Akamai identities.
- **Repeatability:** the desired rule policy is stored in Git and rendered deterministically.
- **Controlled differences:** hostnames, origins, CP codes, certificates, and account-specific behavior IDs differ only through an explicit allowlist.
- **Traceability:** every candidate is tied to a Git commit, template checksum, rendered checksum, property version, test result, and approval.
- **Safe activation:** production uses the exact version tested on the production property’s Akamai staging network.
- **Recovery:** the prior active version remains the documented rollback target.

## Repository guide

| Document | Purpose |
| --- | --- |
| [Operating model](docs/01-operating-model.md) | Ownership boundaries, stacks, source of truth, and terminology. |
| [Environment structure](docs/02-environments-and-allowed-differences.md) | Test and production layout, shared policy, and allowed differences. |
| [Adopting existing properties](docs/03-adopting-existing-properties.md) | Inventory, export, import, and zero-change preview. |
| [Promotion workflow](docs/04-promotion-workflow.md) | Complete test-to-production procedure. |
| [Custom behaviors](docs/05-custom-behaviors.md) | Account dependencies, validation, and cross-account mapping. |
| [Testing and rollback](docs/06-testing-monitoring-and-rollback.md) | Regression gates, smoke tests, monitoring, and recovery. |
| [CI/CD and drift](docs/07-ci-cd-and-drift.md) | Pull-request controls, pipeline stages, and out-of-band change detection. |
| [Pilot plan](docs/08-pilot-plan.md) | A low-risk proof of concept using a diagnostic response header. |
| [Customer walkthrough](docs/09-customer-walkthrough.md) | A concise 10–15 minute way to present the model. |
| [Reference implementation](examples/reference-project/README.md) | Deterministic rule rendering, environment comparison, and Pulumi skeleton. |

## Core rules

1. Git is the desired-state source of truth.
2. One Pulumi stack owns one Akamai property.
3. A production deployment never reads `staging-pulumi.latest_version` as its input.
4. The same Git commit and rule template are used for test and production.
5. Only allowlisted environment values may differ.
6. `prod-pulumi` is tested on the Akamai staging network before production activation.
7. Production activation is a separate approval step and uses an explicit version number.
8. Imported production properties remain protected from deletion and replacement.
9. Rule warnings are reviewed; they are not automatically acknowledged by default.
10. Out-of-band changes are detected and reconciled through Git.

## Try the deterministic example

The example does not contact Akamai. It demonstrates how one rule template is rendered for two environments and how non-allowlisted differences fail validation.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r examples/reference-project/requirements.txt

python examples/reference-project/rulebuilder.py --environment test
python examples/reference-project/rulebuilder.py --environment prod
python examples/reference-project/compare_environments.py
python -m unittest discover examples/reference-project/tests
```

The generated files are written under `dist/` and are intentionally excluded from Git.

## Scope

This is a reference operating model. Contract IDs, group IDs, property IDs, CP codes, hostnames, certificates, and custom behavior identifiers in the example are placeholders and must be replaced with account-specific values before using the Pulumi program.
