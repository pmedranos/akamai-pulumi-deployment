"""Reference Pulumi program for one property stack.

The test and prod stacks run this same program with different environment names.
Both stacks activate only on the Akamai staging network.
"""

from __future__ import annotations

import json

import pulumi
import pulumi_akamai as akamai

from rulebuilder import build_environment


config = pulumi.Config()
environment_name = config.require("environment")
if environment_name not in ("test", "prod"):
    raise ValueError("environment must be test or prod")

built = build_environment(environment_name)
environment = built["environment"]
property_config = environment["property"]

# This reference assumes the edge hostname, certificate, and numeric CP code
# already exist. Import or declare them as Pulumi resources when Pulumi owns
# their lifecycle.
property_resource = akamai.Property(
    "property",
    name=property_config["name"],
    contract_id=environment["akamai"]["contractId"],
    group_id=environment["akamai"]["groupId"],
    product_id=environment["akamai"]["productId"],
    rule_format=environment["ruleFormat"],
    hostnames=[
        akamai.PropertyHostnameArgs(
            cname_from=property_config["hostname"],
            cname_to=property_config["edgeHostname"],
            cert_provisioning_type=property_config["certificateProvisioningType"],
        )
    ],
    rules=json.dumps(built["rules"]),
    version_notes=f"Managed by Pulumi from {built['manifest']['gitCommit']}",
    opts=pulumi.ResourceOptions(protect=True),
)

staging_activation = akamai.PropertyActivation(
    "stagingActivation",
    property_id=property_resource.id,
    version=property_resource.latest_version,
    network="STAGING",
    contacts=environment["activation"]["contacts"],
    auto_acknowledge_rule_warnings=False,
    note=(
        f"Pulumi {environment_name} staging activation; "
        f"rules={built['manifest']['renderedRulesSha256']}"
    ),
)

pulumi.export("environment", environment_name)
pulumi.export("propertyId", property_resource.id)
pulumi.export("propertyVersion", property_resource.latest_version)
pulumi.export("rulesSha256", built["manifest"]["renderedRulesSha256"])
pulumi.export("templateSha256", built["manifest"]["templateSha256"])
pulumi.export("stagingActivationStatus", staging_activation.status)
