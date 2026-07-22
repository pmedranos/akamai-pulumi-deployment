# Reference project

This example demonstrates the repository mechanics without contacting Akamai:

- One Adaptive Media Delivery rule template with the required AMD behaviors.
- Separate test and production environment files.
- Explicit allowed differences.
- Deterministic JSON rendering.
- Template and rendered checksums.
- Semantic comparison that fails on unexpected differences.
- A Pulumi property skeleton for real account integration.

## Files

```text
reference-project/
├── Pulumi.yaml
├── __main__.py
├── requirements.txt
├── rulebuilder.py
├── compare_environments.py
├── environments/
│   ├── test.yaml
│   ├── prod.yaml
│   └── allowed-differences.yaml
├── rules/
│   └── template.json
└── tests/
    └── test_rulebuilder.py
```

## Run the offline demonstration

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install PyYAML==6.0.2

python examples/reference-project/rulebuilder.py --environment test
python examples/reference-project/rulebuilder.py --environment prod
python examples/reference-project/compare_environments.py
python -m unittest discover examples/reference-project/tests
```

## Connect it to Pulumi

Install the full dependencies:

```bash
pip install -r examples/reference-project/requirements.txt
```

Create two stacks using the same project:

```bash
cd examples/reference-project

pulumi stack init test
pulumi config set environment test
pulumi config set akamai:configSection pulumi

pulumi stack init prod
pulumi config set environment prod
pulumi config set akamai:configSection pulumi
```

Before `pulumi up`, replace every placeholder in the environment files and complete the account-specific inventory. The example assumes the edge hostnames, certificates, and CP codes already exist. Import or manage them explicitly if Pulumi will own their lifecycle.

For an existing property, import it into the matching stack before applying the program. A successful adoption must produce a zero-change preview.

## Production activation

The reference property project activates both properties only on Akamai `STAGING`. Use the separate [production activation project](../production-activation/README.md) after the production property candidate passes its staging tests.
