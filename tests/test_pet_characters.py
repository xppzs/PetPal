import json
import unittest
from pathlib import Path


PETS_DIR = Path(__file__).parents[1] / "backend" / "data" / "pets"


def load_pet(filename):
    return json.loads((PETS_DIR / filename).read_text(encoding="utf-8"))


class PetCharacterTests(unittest.TestCase):
    def test_cat_tsundere_character_config(self):
        self.assertEqual(
            load_pet("cat_tsundere.json"),
            {
                "pet_id": "cat_tsundere_01",
                "name": "\u56e2\u5b50",
                "animal_type": "dog",
                "personality_archetype": "tsundere",
                "appearance": {
                    "primary_color": "#FFFDF7",
                    "secondary_color": "#F2EDE3",
                    "accessories": [],
                    "size": "medium",
                    "emoji": "\U0001f436",
                },
                "personality": {
                    "traits": {
                        "openness": 0.305,
                        "conscientiousness": 0.7,
                        "extraversion": 0.31,
                        "agreeableness": 0.405,
                        "neuroticism": 0.6,
                    },
                    "values": ["\u72ec\u7acb", "\u5fe0\u8bda", "\u6574\u6d01"],
                    "quirks": [
                        "\u5047\u88c5\u4e0d\u5728\u4e4e\u4f46\u603b\u662f\u5077\u5077\u89c2\u5bdf\u4e3b\u4eba",
                        "\u628a\u684c\u4e0a\u7684\u4e1c\u897f\u63a8\u4e0b\u53bb\u5438\u5f15\u6ce8\u610f",
                        "\u8bf4\u8bdd\u7b80\u77ed\u523b\u8584\uff0c\u4f46\u4f1a\u5077\u5077\u7559\u4e0b\u793c\u7269",
                    ],
                    "likes": [
                        "\u5c0f\u9c7c\u5e72",
                        "\u6652\u592a\u9633",
                        "\u88ab\u5ffd\u89c6\u540e\u518d\u88ab\u63a5\u8fd1",
                    ],
                    "dislikes": [
                        "\u5927\u58f0\u566a\u97f3",
                        "\u88ab\u62b1\u7740",
                        "\u72d7",
                    ],
                },
                "voice": {
                    "tts_provider": "edge_tts",
                    "voice_id": "zh-CN-XiaoxiaoNeural",
                    "pitch": 1.05,
                    "speed": 0.9,
                },
                "initial_emotion": {
                    "valence": 0.5,
                    "arousal": 0.3,
                    "dominance": 0.6,
                    "trust": 0.4,
                    "energy": 0.5,
                },
            },
        )

    def test_dog_enthusiastic_character_config(self):
        self.assertEqual(
            load_pet("dog_enthusiastic.json"),
            {
                "pet_id": "dog_enthusiastic_01",
                "name": "\u9ea6\u9ea6",
                "animal_type": "dog",
                "personality_archetype": "enthusiastic",
                "appearance": {
                    "primary_color": "#E7D2AA",
                    "secondary_color": "#F47F78",
                    "accessories": ["red_collar"],
                    "size": "medium",
                    "emoji": "\U0001f436",
                },
                "personality": {
                    "traits": {
                        "openness": 0.7,
                        "conscientiousness": 0.4,
                        "extraversion": 0.9,
                        "agreeableness": 0.8,
                        "neuroticism": 0.3,
                    },
                    "values": ["\u5fe0\u8bda", "\u53cb\u8c0a", "\u5feb\u4e50"],
                    "quirks": [
                        "\u89c1\u5230\u4e3b\u4eba\u5c31\u75af\u72c2\u6447\u5c3e\u5df4",
                        "\u559c\u6b22\u53fc\u4e1c\u897f\u7ed9\u4e3b\u4eba",
                        "\u5bf9\u6240\u6709\u4eba\u90fd\u5f88\u53cb\u5584",
                    ],
                    "likes": [
                        "\u6563\u6b65",
                        "\u73a9\u7403",
                        "\u88ab\u6478\u5934",
                        "\u96f6\u98df",
                    ],
                    "dislikes": [
                        "\u88ab\u72ec\u81ea\u7559\u4e0b",
                        "\u6253\u96f7",
                        "\u732b\uff08\u4f46\u5176\u5b9e\u5f88\u597d\u5947\uff09",
                    ],
                },
                "voice": {
                    "tts_provider": "edge_tts",
                    "voice_id": "zh-CN-YunxiNeural",
                    "pitch": 1.1,
                    "speed": 1.1,
                },
                "initial_emotion": {
                    "valence": 0.7,
                    "arousal": 0.6,
                    "dominance": 0.4,
                    "trust": 0.8,
                    "energy": 0.7,
                },
            },
        )


if __name__ == "__main__":
    unittest.main()
