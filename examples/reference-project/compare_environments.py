#!/usr/bin/env python3
"""Compare test and production inputs and rendered rules against an allowlist."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from rulebuilder import ENVIRONMENT_DIR, build_environment, load_yaml


@dataclass(frozen=True)
class Difference:
    path: str
    test_value: Any
    prod_value: Any


def escape_segment(segment: Any) -> str:
    return str(segment).replace("~", "~0").replace("/", "~1")


def differences(test_value: Any, prod_value: Any, path: str = "") -> list[Difference]:
    if isinstance(test_value, dict) and isinstance(prod_value, dict):
        result: list[Difference] = []
        for key in sorted(set(test_value) | set(prod_value)):
            next_path = f"{path}/{escape_segment(key)}"
            if key not in test_value:
                result.append(Difference(next_path, "<MISSING>", prod_value[key]))
            elif key not in prod_value:
                result.append(Difference(next_path, test_value[key], "<MISSING>"))
            else:
                result.extend(differences(test_value[key], prod_value[key], next_path))
        return result

    if isinstance(test_value, list) and isinstance(prod_value, list):
        result = []
        maximum = max(len(test_value), len(prod_value))
        for index in range(maximum):
            next_path = f"{path}/{index}"
            if index >= len(test_value):
                result.append(Difference(next_path, "<MISSING>", prod_value[index]))
            elif index >= len(prod_value):
                result.append(Difference(next_path, test_value[index], "<MISSING>"))
            else:
                result.extend(differences(test_value[index], prod_value[index], next_path))
        return result

    if test_value != prod_value:
        return [Difference(path or "/", test_value, prod_value)]
    return []


def matches_pattern(path: str, pattern: str) -> bool:
    path_segments = [segment for segment in path.split("/") if segment]
    pattern_segments = [segment for segment in pattern.split("/") if segment]

    if len(path_segments) < len(pattern_segments):
        return False

    for actual, expected in zip(path_segments, pattern_segments):
        if expected != "*" and actual != expected:
            return False

    # An allowlisted container path also allows its list or mapping children.
    return True


def unexpected(diffs: list[Difference], patterns: list[str]) -> list[Difference]:
    return [
        difference
        for difference in diffs
        if not any(matches_pattern(difference.path, pattern) for pattern in patterns)
    ]


def print_differences(label: str, diffs: list[Difference]) -> None:
    print(f"\n{label} ({len(diffs)}):")
    for difference in diffs:
        print(
            f"  {difference.path}: "
            f"{difference.test_value!r} -> {difference.prod_value!r}"
        )


def compare() -> tuple[list[Difference], list[Difference]]:
    test = build_environment("test")
    prod = build_environment("prod")
    allowlist = load_yaml(ENVIRONMENT_DIR / "allowed-differences.yaml")

    config_diffs = differences(test["environment"], prod["environment"])
    rule_diffs = differences(test["rules"], prod["rules"])

    config_unexpected = unexpected(config_diffs, allowlist["allowedConfigPaths"])
    rule_unexpected = unexpected(rule_diffs, allowlist["allowedRulePaths"])

    print_differences("Allowlisted environment differences", config_diffs)
    print_differences("Allowlisted rendered-rule differences", rule_diffs)

    return config_unexpected, rule_unexpected


def main() -> None:
    config_unexpected, rule_unexpected = compare()
    if config_unexpected or rule_unexpected:
        print_differences("Unexpected environment differences", config_unexpected)
        print_differences("Unexpected rendered-rule differences", rule_unexpected)
        raise SystemExit(1)
    print("\nPASS: all environment and rendered-rule differences are allowlisted")


if __name__ == "__main__":
    main()
