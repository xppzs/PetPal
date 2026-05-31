import sys
import unittest
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from models.pet import PetCharacter


class PetCharacterSourcePathTest(unittest.TestCase):
    def test_loaded_characters_retain_their_existing_json_source_path(self) -> None:
        pets = {pet.pet_id: pet for pet in PetCharacter.load_defaults()}

        dango = pets["cat_tsundere_01"]
        maimai = pets["dog_enthusiastic_01"]

        self.assertEqual(Path(dango.source_path).name, "cat_tsundere.json")
        self.assertTrue(Path(dango.source_path).exists())
        self.assertEqual(Path(maimai.source_path).name, "dog_enthusiastic.json")
        self.assertTrue(Path(maimai.source_path).exists())


if __name__ == "__main__":
    unittest.main()
