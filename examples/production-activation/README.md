# Production activation project

This optional Pulumi project separates production activation from property modification.

It accepts an explicit property ID and version that have already passed:

1. Test-property regression.
2. Environment and rendered-rule comparison.
3. `prod-pulumi` activation on Akamai staging.
4. Production-property smoke testing.
5. Named production approval.

## Configure

```bash
pulumi stack init production
pulumi config set propertyId prp_222222
pulumi config set approvedVersion 42
pulumi config set approvedRulesSha256 57ba29...
pulumi config set ticketId CHG-12345
pulumi config set --path 'notificationEmails[0]' operations@example.com
pulumi config set akamai:configSection production-activation
```

## Preview and activate

```bash
pulumi preview --diff
pulumi up
```

The approval system should verify the property ID, version, checksum, test record, and ticket before allowing `pulumi up`.

This project does not calculate `latest_version` and does not modify property rules.
