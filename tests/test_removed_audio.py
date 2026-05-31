import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read(*parts: str) -> str:
    return ROOT.joinpath(*parts).read_text(encoding="utf-8")


class RemovedAudioFeatureRegressionTests(unittest.TestCase):
    def test_backend_tts_implementation_routes_dependency_and_config_are_removed(self):
        main = read("backend", "main.py")
        requirements = read("backend", "requirements.txt")
        env_example = read(".env.example")

        for path in (
            ROOT / "backend" / "tts" / "__init__.py",
            ROOT / "backend" / "tts" / "edge_tts_provider.py",
            ROOT / "backend" / "tts" / "tts_engine.py",
        ):
            self.assertFalse(path.exists(), path)

        self.assertNotIn("TTSEngine", main)
        self.assertNotIn("/api/tts/", main)
        self.assertNotIn("edge-tts", requirements.lower())
        self.assertNotIn("TTS_", env_example)

    def test_frontend_stt_controls_voice_settings_and_voice_models_are_removed(self):
        settings_panel = read("src", "components", "settings", "SettingsPanel.tsx")
        settings_store = read("src", "stores", "settingsStore.ts")
        pet_types = read("src", "types", "pet.ts")
        pet_store = read("src", "stores", "petStore.ts")

        self.assertFalse((ROOT / "src" / "components" / "chat" / "STTButton.tsx").exists())
        self.assertFalse((ROOT / "src" / "services" / "sttManager.ts").exists())
        self.assertNotIn("VoiceSettings", settings_panel)
        self.assertNotIn("ttsEnabled", settings_store)
        self.assertNotIn("ttsVoice", settings_store)
        self.assertNotIn("PetVoice", pet_types)
        self.assertNotIn("voice:", pet_store)

    def test_text_reply_protocol_replaces_the_retired_speak_event(self):
        app = read("src", "App.tsx")
        protocol = read("src", "types", "wsProtocol.ts")
        validator = read("src", "hooks", "wsProtocolValidation.ts")
        backend = read("backend", "main.py")

        for source in (app, protocol, validator, backend):
            self.assertIn("pet_reply", source)
            self.assertNotIn("pet_speak", source)

    def test_line_dog_speak_state_and_assets_are_removed(self):
        manifest = read("src", "components", "desktop", "lineDogAnimations.ts")
        avatar = read("src", "components", "desktop", "LineDogAvatar.tsx")
        sprite = read("src", "components", "desktop", "PetSprite.tsx")

        self.assertNotIn("'speak'", manifest)
        self.assertNotIn("'speak'", avatar)
        self.assertNotIn("visualState = 'speak'", sprite)
        for pet in ("tuanzai", "maimai"):
            self.assertFalse(ROOT.joinpath("public", "line-dogs", pet, "speak.gif").exists())

    def test_window_and_tray_start_topmost(self):
        main = read("electron", "main.ts")
        tray = read("electron", "tray.ts")

        self.assertIn("alwaysOnTop: true", main)
        self.assertIn("checked: true", tray)


if __name__ == "__main__":
    unittest.main()
