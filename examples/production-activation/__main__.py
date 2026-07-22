"""Activate one explicitly approved property version on Akamai production."""

import pulumi
import pulumi_akamai as akamai


config = pulumi.Config()
property_id = config.require("propertyId")
approved_version = config.require_int("approvedVersion")
rules_sha256 = config.require("approvedRulesSha256")
ticket_id = config.require("ticketId")
contacts = config.require_object("notificationEmails")

if not isinstance(contacts, list) or not contacts:
    raise ValueError("notificationEmails must contain at least one address")

activation = akamai.PropertyActivation(
    "productionActivation",
    property_id=property_id,
    version=approved_version,
    network="PRODUCTION",
    contacts=contacts,
    auto_acknowledge_rule_warnings=False,
    note=(
        f"Approved production activation; ticket={ticket_id}; "
        f"rules={rules_sha256}"
    ),
)

pulumi.export("propertyId", property_id)
pulumi.export("activatedVersion", approved_version)
pulumi.export("rulesSha256", rules_sha256)
pulumi.export("activationId", activation.id)
pulumi.export("activationStatus", activation.status)
