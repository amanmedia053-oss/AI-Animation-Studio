import unittest

from tools.character_blueprint import (
    HUMANOID_BONES,
    build_character_blueprint,
    slugify,
)

class CharacterBlueprintTests(unittest.TestCase):
    def test_builds_humanoid_skeleton_with_valid_parents(self):
        blueprint = build_character_blueprint("Traveler")
        bones = blueprint["rig"]["skeleton"]
        names = {bone["name"] for bone in bones}
        self.assertEqual(len(bones), len(HUMANOID_BONES))
        self.assertIn("head", names)
        self.assertIn("hand.L", names)
        self.assertIn("foot.R", names)
        self.assertTrue(all(b["parent"] is None or b["parent"] in names for b in bones))

    def test_blueprint_is_explicitly_not_a_generated_rig(self):
        blueprint = build_character_blueprint("سارا", language="ps")
        self.assertEqual(blueprint["visual_target"], "photorealistic_human")
        self.assertFalse(blueprint["asset_status"]["mesh_generated"])
        self.assertFalse(blueprint["asset_status"]["rig_generated"])
        self.assertFalse(blueprint["asset_status"]["ready_for_animation"])
        self.assertTrue(blueprint["rig"]["facial_controls"])

    def test_child_proportion_preset(self):
        blueprint = build_character_blueprint("Child", "realistic_child")
        self.assertEqual(blueprint["proportions"]["total_height"], 5.5)

    def test_rejects_missing_name_and_unknown_preset(self):
        with self.assertRaises(ValueError):
            build_character_blueprint(" ")
        with self.assertRaises(ValueError):
            build_character_blueprint("Person", "cartoon")

    def test_slugify(self):
        self.assertEqual(slugify("Main Character 01"), "main-character-01")
        with self.assertRaises(ValueError):
            slugify(" !!! ")

if __name__ == "__main__":
    unittest.main()
