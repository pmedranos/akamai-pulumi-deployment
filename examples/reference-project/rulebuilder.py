#!/usr/bin/env python3
"""Render one Akamai rule template for an explicit environment."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

import yaml


PROJECT_DIR = Path(__file__).resolve().parent
ENVIRONMENT_DIR = PROJECT_DIR / "environments"
TEMPLATE_PATH = PROJECT_DIR / "rules" / "template.json"
DIST_DIR = PROJECT_DIR / "dist"

REQUIRED_BEHAVIORS = (
    "origin",
    "cpCode",
    "caching",
    "originCharacteristics",
    "clientCharacteristics",
    "segmentedMediaOptimization",
    "contentCharacteristicsAMD",
    "customBehavior",
)


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a YAML mapping in {path}")
    return data


def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256(value: Any) -> str:
    return hashlib.sha256(canonical_json_bytes(value)).hexdigest()


def current_git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=PROJECT_DIR,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "UNCOMMITTED"


def token_values(environment: dict[str, Any]) -> dict[str, Any]:
    return {
        "${ORIGIN_HOSTNAME}": environment["property"]["originHostname"],
        "${CP_CODE_ID}": int(environment["property"]["cpCodeId"]),
        "${CACHE_TTL}": environment["property"]["cacheTtl"],
        "${CUSTOM_METADATA_ID}": environment["customBehaviors"]["customLogic"][
            "behaviorId"
        ],
    }


def substitute(value: Any, tokens: dict[str, Any]) -> Any:
    if isinstance(value, dict):
        return {key: substitute(item, tokens) for key, item in value.items()}
    if isinstance(value, list):
        return [substitute(item, tokens) for item in value]
    if isinstance(value, str):
        if value in tokens:
            return tokens[value]
        rendered = value
        for token, replacement in tokens.items():
            if token in rendered:
                rendered = rendered.replace(token, str(replacement))
        return rendered
    return value


def find_behaviors(rule: dict[str, Any], behavior_name: str) -> list[dict[str, Any]]:
    matches = [
        behavior
        for behavior in rule.get("behaviors", [])
        if behavior.get("name") == behavior_name
    ]
    for child in rule.get("children", []):
        matches.extend(find_behaviors(child, behavior_name))
    return matches


def validate_rules(payload: dict[str, Any]) -> None:
    if "rules" not in payload or payload["rules"].get("name") != "default":
        raise ValueError("The rendered payload must contain a default root rule")

    if payload["rules"].get("options", {}).get("is_secure") is not False:
        raise ValueError("The AMD example requires is_secure=false for Standard TLS")

    for behavior_name in REQUIRED_BEHAVIORS:
        count = len(find_behaviors(payload["rules"], behavior_name))
        if count != 1:
            raise ValueError(
                f"Expected exactly one {behavior_name} behavior in the example; found {count}"
            )

    rendered_text = json.dumps(payload)
    if "${" in rendered_text:
        raise ValueError("Rendered rules contain an unresolved placeholder")


def build_environment(environment_name: str) -> dict[str, Any]:
    environment_path = ENVIRONMENT_DIR / f"{environment_name}.yaml"
    environment = load_yaml(environment_path)

    with TEMPLATE_PATH.open("r", encoding="utf-8") as handle:
        template = json.load(handle)

    rendered = substitute(copy.deepcopy(template), token_values(environment))
    validate_rules(rendered)

    manifest = {
        "environment": environment_name,
        "gitCommit": current_git_commit(),
        "ruleFormat": environment["ruleFormat"],
        "templateSha256": sha256(template),
        "renderedRulesSha256": sha256(rendered),
        "propertyName": environment["property"]["name"],
        "propertyId": environment["property"]["id"],
    }

    return {
        "environment": environment,
        "template": template,
        "rules": rendered,
        "manifest": manifest,
    }


def write_environment(environment_name: str) -> Path:
    result = build_environment(environment_name)
    output_dir = DIST_DIR / environment_name
    output_dir.mkdir(parents=True, exist_ok=True)

    rules_path = output_dir / "rules.json"
    manifest_path = output_dir / "manifest.json"
    rules_path.write_text(json.dumps(result["rules"], indent=2) + "\n", encoding="utf-8")
    manifest_path.write_text(
        json.dumps(result["manifest"], indent=2) + "\n", encoding="utf-8"
    )
    return output_dir


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--environment", choices=("test", "prod"), required=True)
    args = parser.parse_args()

    output_dir = write_environment(args.environment)
    result = build_environment(args.environment)
    print(f"Rendered {args.environment} rules to {output_dir}")
    print(f"Template SHA-256: {result['manifest']['templateSha256']}")
    print(f"Rendered SHA-256: {result['manifest']['renderedRulesSha256']}")


if __name__ == "__main__":
    main()
