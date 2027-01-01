import unittest
from tools.character_blueprint import build_character_blueprint

class CharacterContractTests(unittest.TestCase):
    def test_face_and_body_controls_are_declared(self):
        blueprint = build_character_blueprint("Actor")
        controls = blueprint["rig"]["facial_controls"]
        self.assertIn("jaw_open", controls)
        self.assertIn("blink.L", controls)
        self.assertIn("eye_look_x", controls)

    def test_natural_motion_requirements_are_declared(self):
        requirements = build_character_blueprint("Actor")["animation_requirements"]
        self.assertEqual(requirements["motion_style"], "natural_biomechanical")
        self.assertTrue(requirements["foot_contact_and_planting"])
        self.assertTrue(requirements["weight_shift"])
