# Testing, monitoring, and rollback

## Testing layers

Use several layers rather than treating a successful activation as proof of correctness.

### Build-time tests

- JSON parses successfully.
- No unresolved placeholder exists.
- Expected behaviors appear exactly where intended.
- Transformations fail when they find zero or multiple unexpected matches.
- Test and production use the same template checksum.
- Environment differences and rendered rule differences are allowlisted.

### Test-property regression

Run against `staging-pulumi` on the Akamai staging network:

- Origin connectivity and Host header behavior.
- Expected status codes.
- Cache MISS, HIT, and revalidation behavior.
- Cache key construction.
- TTL and `Age` behavior.
- Redirects.
- CORS headers and preflight requests.
- Range requests and `206 Partial Content` where media delivery requires them.
- Authentication and token validation.
- Error handling and failover.
- Every custom behavior’s observable effect.
- Negative cases that must be denied or bypassed.
- Presence of the Akamai staging response marker.

### Production-property staging tests

Run critical tests again against `prod-pulumi` on the Akamai staging network. This catches differences in:

- Property and edge hostnames.
- Certificate association.
- Production origin.
- CP code.
- Product or contract entitlement.
- Account-level custom behavior mapping.
- Existing property history and includes.

## Regression-test record

Store a machine-readable result with the promotion manifest:

```yaml
testRun: regression-2026-07-22-104
propertyId: prp_111111
propertyVersion: 18
network: STAGING
rulesSha256: a3710c...
result: PASSED
tests:
  originConnectivity: PASSED
  cacheBehavior: PASSED
  rangeRequests: PASSED
  cors: PASSED
  customBehaviorDownloadReceipt: PASSED
```

## Production observation

Before activation, assign an owner for each signal:

- Origin error rate.
- Edge `4xx` and `5xx` rates.
- Cache-hit ratio.
- Origin offload.
- Latency.
- Media start and playback health where applicable.
- Authentication failures.
- Custom-behavior-specific logs or downstream events.

Define the observation window and thresholds in the change record.

## Rollback plan

The rollback target is the last known-good production version, recorded before activation.

```yaml
propertyId: prp_222222
candidateVersion: 42
rollbackVersion: 41
activationOwner: operator@example.com
rollbackDecisionOwner: approver@example.com
```

Rollback procedure:

1. Confirm the incident is correlated with the new activation.
2. Announce rollback ownership.
3. Reactivate the recorded prior version using the approved operational method.
4. Monitor until health returns to baseline.
5. Preserve logs and activation identifiers.
6. Revert or correct the Git change through a pull request.
7. Do not use `pulumi refresh` to make unintended live drift appear legitimate.

Where eligible, Akamai Fast Fallback can accelerate restoration shortly after a completed production activation. The documented prior version remains necessary even when that window is unavailable.

## Test-property production activation

For higher fidelity, an isolated test property can optionally be activated on the Akamai production network if it uses a non-customer hostname and has no customer traffic. Treat this as an additional test stage, not a substitute for validating `prod-pulumi` on Akamai staging.
