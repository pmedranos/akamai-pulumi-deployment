# Environments and allowed differences

## Recommended structure

```text
akamai-as-code/
├── Pulumi.yaml
├── __main__.py
├── rules/
│   ├── template.json
│   └── fragments/
├── environments/
│   ├── test.yaml
│   ├── prod.yaml
│   └── allowed-differences.yaml
├── rulebuilder.py
├── compare_environments.py
└── tests/
```

The rule template defines shared behavior. Environment files supply values that legitimately differ.

## Shared policy

The following should normally remain identical:

- Rule names, nesting, and execution order.
- Match criteria.
- Cache strategy and TTL policy.
- CORS policy.
- Redirect logic.
- Request and response header behavior.
- Media-delivery behavior.
- Authentication and access-control intent.
- Custom behavior placement and expected purpose.
- Rule format.
- Product family.

## Environment-specific values

The following commonly differ:

| Category | Test property | Production property |
| --- | --- | --- |
| Property identity | `staging-pulumi` and its property ID | `prod-pulumi` and its property ID |
| Property hostname | Test hostname | Customer hostname |
| Edge hostname | Test edge hostname | Production edge hostname |
| Origin | Test origin | Production origin |
| CP code | Test reporting CP code | Production reporting CP code |
| Certificate | Test certificate association | Production certificate association |
| Activation contacts | Development/test team | Production/on-call team |
| Custom behavior ID | Test-account ID | Production-account ID when accounts differ |

## Allowlist example

The example project uses JSON-pointer-style paths:

```yaml
allowedConfigPaths:
  - /environment
  - /property/name
  - /property/id
  - /property/hostname
  - /property/edgeHostname
  - /property/originHostname
  - /property/cpCodeId
  - /property/certificateProvisioningType
  - /activation/contacts
  - /customBehaviors/*/behaviorId

allowedRulePaths:
  - /rules/behaviors/0/options/hostname
  - /rules/behaviors/1/options/value/id
  - /rules/behaviors/3/options/behaviorId
```

Wildcard segments match one mapping key. Keep the rule-path list narrow. If rule ordering changes, review and update the expected paths rather than widening the wildcard.

## Validation gates

Promotion requires all of the following:

1. Test and production use the same Git commit.
2. Test and production use the same rule-template checksum.
3. Every environment configuration difference is allowlisted.
4. Every rendered rule difference is allowlisted.
5. No unresolved placeholder remains.
6. Required custom behaviors and overrides exist in the target account.
7. The pinned rule format supports all behaviors used by the property.

## Why not copy the live test property

Reading the live `staging-pulumi` rule tree during production deployment can accidentally promote:

- A manual UI change.
- An untested latest draft.
- A test origin or hostname.
- A test CP code.
- An account-specific custom behavior ID.
- A different rule format.

The safer model rebuilds both environments from a shared source template and verifies the difference set.

## Promotion metadata

Record both a template checksum and rendered checksums:

```yaml
gitCommit: 4ab71c...
templateSha256: 1954ab...
testRulesSha256: a3710c...
prodRulesSha256: 57ba29...
testPropertyVersion: 18
prodCandidateVersion: 42
ruleFormat: v2026-02-16
testRun: regression-2026-07-22-104
approvedBy: reviewer@example.com
```

Rendered checksums are expected to differ when origins, CP codes, or custom behavior IDs differ. The template checksum must remain identical.
