from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from compare_environments import differences, matches_pattern, unexpected  # noqa: E402
from rulebuilder import build_environment, find_behaviors  # noqa: E402


class RuleBuilderTests(unittest.TestCase):
    def test_both_environments_use_same_template(self) -> None:
        test = build_environment("test")
        prod = build_environment("prod")
        self.assertEqual(
            test["manifest"]["templateSha256"],
            prod["manifest"]["templateSha256"],
        )

    def test_rendered_values_are_environment_specific(self) -> None:
        test = build_environment("test")
        prod = build_environment("prod")

        test_origin = find_behaviors(test["rules"]["rules"], "origin")[0]
        prod_origin = find_behaviors(prod["rules"]["rules"], "origin")[0]
        self.assertEqual(
            test_origin["options"]["hostname"], "staging-origin.example.com"
        )
        self.assertEqual(prod_origin["options"]["hostname"], "origin.example.com")

        test_cp_code = find_behaviors(test["rules"]["rules"], "cpCode")[0]
        prod_cp_code = find_behaviors(prod["rules"]["rules"], "cpCode")[0]
        self.assertEqual(test_cp_code["options"]["value"]["id"], 111111)
        self.assertEqual(prod_cp_code["options"]["value"]["id"], 222222)

        test_custom_behavior = find_behaviors(
            test["rules"]["rules"], "customBehavior"
        )[0]
        prod_custom_behavior = find_behaviors(
            prod["rules"]["rules"], "customBehavior"
        )[0]
        self.assertEqual(
            test_custom_behavior["options"]["behaviorId"], "cbe_TEST"
        )
        self.assertEqual(
            prod_custom_behavior["options"]["behaviorId"], "cbe_PROD"
        )
        self.assertEqual(test_custom_behavior["options"]["name"], "custom-logic")
        self.assertEqual(prod_custom_behavior["options"]["name"], "custom-logic")

    def test_amd_template_contains_required_behavior_sequence(self) -> None:
        rules = build_environment("test")["rules"]["rules"]
        behavior_names = [behavior["name"] for behavior in rules["behaviors"]]

        self.assertEqual(
            behavior_names,
            [
                "origin",
                "cpCode",
                "caching",
                "originCharacteristics",
                "clientCharacteristics",
                "segmentedMediaOptimization",
                "contentCharacteristicsAMD",
                "customBehavior",
            ],
        )
        self.assertIs(rules["options"]["is_secure"], False)

        caching = find_behaviors(rules, "caching")[0]
        self.assertEqual(caching["options"]["ttl"], "10m")

        segmented_media = find_behaviors(rules, "segmentedMediaOptimization")[0]
        self.assertEqual(segmented_media["options"]["behavior"], "ON_DEMAND")
        self.assertIs(segmented_media["options"]["enableUplinkQuic"], False)

        content = find_behaviors(rules, "contentCharacteristicsAMD")[0]
        self.assertEqual(content["options"]["contentType"], "HD")

    def test_allowlist_wildcard_matches_one_mapping_segment(self) -> None:
        self.assertTrue(
            matches_pattern(
                "/customBehaviors/customLogic/behaviorId",
                "/customBehaviors/*/behaviorId",
            )
        )
        self.assertFalse(
            matches_pattern(
                "/customBehaviors/customLogic/expectedName",
                "/customBehaviors/*/behaviorId",
            )
        )

    def test_unexpected_policy_change_is_detected(self) -> None:
        test = build_environment("test")["environment"]
        modified = copy.deepcopy(test)
        modified["ruleFormat"] = "latest"
        diff = differences(test, modified)
        failures = unexpected(diff, ["/property/name"])
        self.assertEqual([item.path for item in failures], ["/ruleFormat"])


if __name__ == "__main__":
    unittest.main()
