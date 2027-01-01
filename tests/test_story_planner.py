import unittest
from tools.story_planner import build_plan, infer_environment, split_beats

class StoryPlannerTests(unittest.TestCase):
    def test_rejects_empty_story(self):
        with self.assertRaises(ValueError):
            build_plan("  ")

    def test_splits_pashto_and_english_sentences(self):
        self.assertEqual(len(split_beats("لومړۍ صحنه. دوهمه صحنه؟ Third scene!")), 3)

    def test_environment_detection(self):
        self.assertEqual(infer_environment("A fish swims in the ocean"), "underwater_world")
        self.assertEqual(infer_environment("هلک په ځنګل کې روان دی"), "forest")

    def test_plan_is_not_render_ready(self):
        plan = build_plan("A child walks into a forest. A bird flies above.")
        self.assertEqual(plan["scene_count"], 2)
        self.assertFalse(plan["validation"]["ready_to_render"])
        self.assertEqual(plan["scenes"][0]["camera"]["shot_type"], "wide_establishing")
        self.assertEqual(plan["scenes"][1]["camera"]["shot_type"], "medium_character")

if __name__ == "__main__":
    unittest.main()
