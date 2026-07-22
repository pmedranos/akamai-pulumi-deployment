# CI/CD and drift control

## Pull-request pipeline

A pull request should run these gates in order:

1. Install locked dependencies.
2. Validate YAML and JSON.
3. Run rule-builder unit tests.
4. Render test and production rules.
5. Compare environment configuration against the allowlist.
6. Compare rendered rules against the rule allowlist.
7. Validate custom behavior and override dependencies through read-only calls.
8. Run Pulumi preview for the test stack.
9. Evaluate the plan against policy.

Example commands:

```bash
python examples/reference-project/rulebuilder.py --environment test
python examples/reference-project/rulebuilder.py --environment prod
python examples/reference-project/compare_environments.py
python -m unittest discover examples/reference-project/tests
pulumi preview --stack test --diff --refresh
```

## Plan policy

Block the pull request when the plan contains:

- A property, CP-code, or edge-hostname replacement.
- A deletion.
- Production activation.
- An unexpected rule-format change.
- A non-allowlisted environment difference.
- A missing or inactive custom dependency.
- A change that automatically acknowledges all warnings without explicit approval.

## Merge pipeline

The merge pipeline:

1. Applies the test stack.
2. Waits for `staging-pulumi` Akamai staging activation.
3. Runs regression tests.
4. Generates the promotion manifest.
5. Publishes the immutable manifest and test evidence.

It does not update `prod-pulumi` unless the candidate passes and is approved.

## Production-candidate pipeline

The production-candidate pipeline:

1. Checks out the approved commit.
2. Rebuilds artifacts.
3. Revalidates the allowlist.
4. Previews the production stack.
5. Requires approval.
6. Applies `prod-pulumi` and activates it on Akamai staging.
7. Runs production-property tests.
8. Records the explicit candidate version.

## Production-activation pipeline

The final job accepts immutable inputs:

- Property ID.
- Approved version.
- Rendered checksum.
- Test result identifier.
- Change ticket.
- Approver.

It verifies those values and performs only the production activation. It must not rebuild from a different commit or resolve the latest version dynamically.

## Credential separation

Recommended credential scopes:

| Job | Access |
| --- | --- |
| Pull request | Read-only PAPI access for validation and preview. |
| Test deployment | Write access to the test property and staging activation. |
| Production candidate | Write access to `prod-pulumi` and staging activation. |
| Production activation | Activation permission for an explicit production version; no property-rule modification when separation is available. |

Store `.edgerc` material in the CI secret manager and create the file only for the job. Never commit it.

## Drift detection

Run on a schedule:

```bash
pulumi refresh --preview-only --expect-no-changes --stack test
pulumi refresh --preview-only --expect-no-changes --stack prod
```

This detects live changes without adopting them into Pulumi state.

When drift is detected:

1. Freeze deployment for the affected property.
2. Identify the actor and reason.
3. Export the live property version.
4. Decide whether Git or the live property is correct.
5. Create a pull request to reproduce or revert the change.
6. Run the normal test and promotion workflow.
7. Update state only after the desired source is reconciled.

## Break-glass changes

If an urgent Property Manager change is required:

- Record the ticket, operator, property version, and exact change.
- Keep the change as small as possible.
- Export the resulting live configuration.
- Open a reconciliation pull request immediately.
- Do not allow subsequent automated deployment until reconciliation is complete.

## Concurrency

Serialize updates per Pulumi stack. Two pipelines must not update the same property simultaneously. Use the Pulumi backend lock and CI environment controls to enforce this.
