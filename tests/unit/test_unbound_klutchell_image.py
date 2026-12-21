"""Unbound defaults must use the maintained klutchell image and its runtime paths."""

from __future__ import annotations

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DEFAULTS = ROOT / "roles" / "unbound" / "defaults" / "main.yml"
CONF_TEMPLATE = ROOT / "roles" / "unbound" / "templates" / "unbound.conf.j2"
COMPOSE_TEMPLATE = ROOT / "roles" / "unbound" / "templates" / "docker-compose.yml.j2"
PINNED_IMAGE = "klutchell/unbound:1.26.3"


def load_defaults() -> dict:
    return yaml.safe_load(DEFAULTS.read_text(encoding="utf-8"))


class UnboundKlutchellImageTests(unittest.TestCase):
    def test_all_architectures_use_the_pinned_klutchell_image(self) -> None:
        defaults = load_defaults()
        self.assertEqual(defaults["unbound_image_arch_default"], PINNED_IMAGE)
        self.assertTrue(defaults["unbound_image_arch_map"])
        for arch, image in defaults["unbound_image_arch_map"].items():
            self.assertEqual(image, PINNED_IMAGE, arch)
            self.assertNotIn("latest", image)

    def test_defaults_match_klutchell_runtime_user_and_paths(self) -> None:
        defaults = load_defaults()
        self.assertEqual(defaults["unbound_username"], "unbound")
        self.assertEqual(defaults["unbound_directory"], "/var/unbound")
        self.assertEqual(defaults["unbound_config_path"], "/etc/unbound/unbound.conf")
        self.assertEqual(
            defaults["unbound_auto_trust_anchor_file"],
            "/var/unbound/root.key",
        )
        self.assertEqual(
            defaults["unbound_root_hints_path"],
            "{{ unbound_directory }}/root.hints",
        )

    def test_templates_do_not_use_mvance_container_paths(self) -> None:
        conf = CONF_TEMPLATE.read_text(encoding="utf-8")
        compose = COMPOSE_TEMPLATE.read_text(encoding="utf-8")
        self.assertNotIn("/opt/unbound/etc/unbound", conf)
        self.assertNotIn("mvance/unbound", compose)
        self.assertIn("unbound_config_path", compose)
        self.assertNotIn("a-records.conf", conf)
        self.assertNotIn("srv-records.conf", conf)


if __name__ == "__main__":
    unittest.main()
