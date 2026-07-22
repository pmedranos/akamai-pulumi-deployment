# Adopting existing properties

Adoption is complete only when the existing property is represented in code and Pulumi proposes no change.

## 1. Freeze configuration changes

Choose a short onboarding window during which Property Manager edits are paused. Record any emergency exception immediately.

## 2. Inventory both properties

For `staging-pulumi` and `prod-pulumi`, capture:

- Account or switchkey context.
- Contract, group, product, and property IDs.
- Property name.
- Latest, staging, and production versions.
- Selected baseline version.
- Rule format.
- Property and edge hostnames.
- Certificate provisioning type.
- CP codes and every rule location in which they appear.
- Custom behavior and custom override IDs.
- Includes, Cloudlets, and other external dependencies.
- Activation contacts.
- Current DNS targets.

Use the production-active version as the initial production baseline unless the owner explicitly selects another version. Do not silently fall back to the latest draft.

## 3. Export the baseline

Export the complete rule tree through PAPI, the Akamai CLI, or the provider data source.

Keep two forms:

- An untouched export for audit and troubleshooting.
- A normalized rule template used by the repository.

Avoid scraping escaped JSON from terminal output. Use a file-oriented export and validate it with a JSON parser.

## 4. Create environment mappings

Move property-specific values into `environments/test.yaml` and `environments/prod.yaml`. Add only legitimate differences to `allowed-differences.yaml`.

Build both rule trees and compare the production render to the selected production baseline before importing.

## 5. Import the property

The provider version used by the project determines the exact import identifier. A common property form is:

```bash
pulumi stack select prod
pulumi import \
  akamai:index/property:Property \
  property \
  'prp_123,ctr_456,grp_789'
```

Repeat the process in the test stack for `staging-pulumi`. Import other resources that Pulumi will own, such as edge hostnames or CP codes, using the import format documented for the locked provider version.

## 6. Add generated declarations to code

Preserve the actual values emitted by the import, including:

- Property name.
- Contract, group, and product.
- Hostnames.
- Rule format.
- Full rules.
- Resource protection.

Replace literal rule JSON with the deterministic renderer only after proving that it generates the same semantic rule tree.

## 7. Reach zero change

Run:

```bash
pulumi preview --stack test --diff
pulumi preview --stack prod --diff
```

Expected result: no create, update, replacement, or deletion.

If a difference appears:

1. Stop.
2. Identify whether code, state, or the live property is different.
3. Correct the code or environment mapping.
4. Rebuild the rule artifacts.
5. Preview again.

Do not accept a replacement to make adoption easier. Production protection should block it.

## 8. Establish the drift baseline

After both stacks are clean, record:

- Stack name and backend.
- Property ID and version.
- Git commit.
- Template and rendered checksums.
- Date and operator.

This is the baseline against which scheduled drift checks operate.
