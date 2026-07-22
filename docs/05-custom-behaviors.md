# Custom behaviors and overrides

## What Pulumi manages

Pulumi manages the reference to a custom behavior inside the property rule tree. It does not create the custom XML metadata object itself.

An Akamai representative provisions the account-level custom behavior. PAPI exposes it through the custom-behavior endpoints, and the rule tree references its `behaviorId`.

Example rule fragment:

```json
{
  "name": "customBehavior",
  "options": {
    "behaviorId": "cbe_12345",
    "name": "download-receipt"
  }
}
```

## Dependency inventory

Record each dependency by intent rather than by ID alone:

```yaml
customBehaviors:
  downloadReceipt:
    expectedName: DLR
    behaviorId: cbe_12345
    expectedStatus: ACTIVE
    expectedDescription: Custom download receipt
```

The ID is an environment value. The expected name, purpose, placement, and behavior are shared policy.

## Preflight validation

Before preview or deployment:

1. Authenticate in the target account or switchkey context.
2. List available custom behaviors.
3. Confirm the configured ID exists.
4. Confirm the status is `ACTIVE`.
5. Confirm the name matches the expected name.
6. Optionally compare a recorded XML or description checksum.
7. Confirm the property’s pinned rule format supports `customBehavior`.
8. Confirm the behavior is available for the target product and property.
9. Fail the deployment if any check is inconclusive.

Do not silently remove an unavailable custom behavior. That changes delivery behavior and can hide an account-provisioning problem.

## Same-account promotion

When both properties are in the same account, the same account-level custom behavior ID may be reusable. Still run preflight validation for both properties.

## Cross-account promotion

Custom behavior IDs should be treated as account-scoped. If test and production use different accounts:

1. Ask Akamai to provision equivalent metadata in the destination account.
2. Record the destination ID.
3. Compare name, description, and preferably XML checksum.
4. Add only the ID path to the environment allowlist.
5. Test the destination mapping on `prod-pulumi` in Akamai staging.

Example mapping:

```yaml
test:
  downloadReceipt: cbe_12345

prod:
  downloadReceipt: cbe_98765
```

## Legacy advanced behavior

An `advanced` behavior containing inline XML is not the same as a `customBehavior` reference. During adoption:

- Preserve it as opaque configuration.
- Do not strip its UUID or XML during normalization.
- Record where it executes.
- Ask whether the metadata should be converted into an account-level custom behavior.
- Require targeted regression tests before any conversion.

## Custom overrides

Custom overrides execute after the main rule tree and are represented separately from normal behaviors. Inventory and validate their `overrideId` independently.

Because an override can modify the final metadata outcome, a change to an override ID requires explicit review even if the ID path is allowlisted.

## Removal

If an account-level custom behavior is removed, existing property references may become locked or otherwise difficult to edit. Removal requires coordination with Akamai and should not be performed as an ordinary property-rule change.

## Official references

- [Akamai custom behaviors and overrides](https://techdocs.akamai.com/property-mgr/reference/custom-behaviors-and-overrides)
- [List custom behaviors](https://techdocs.akamai.com/property-mgr/reference/get-custom-behaviors)
- [Pulumi Akamai Property resource](https://www.pulumi.com/registry/packages/akamai/api-docs/property/)
