"""Template conformance test; no client source or canonical checkout is needed."""
from pathlib import Path
import json
import sys
import unittest

PROJECT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT))
from verify_sdk import verify_sdk
sys.path.insert(0, str(verify_sdk(PROJECT)))
from provider_contract import validate_event, validate_frame, validate_manifest
from provider import create_provider
from check_voice import review

NOW = 1_800_000_000_000
SESSION = "1" * 32


class TemplateConformanceTests(unittest.TestCase):
    def test_manifest_controls_frames_and_stop(self):
        provider = create_provider()
        manifest = validate_manifest(provider.get_manifest())
        self.assertEqual(manifest, json.loads((PROJECT / "provider-manifest.json").read_text()))
        provider.start({"session_id": SESSION, "surface": manifest["output"]})
        frame = validate_frame(provider.update(NOW), manifest, SESSION, NOW)
        sequence = frame["sequence"]
        for control in manifest["controls"]:
            for choice in control.get("options", [control]):
                provider.handle_event(validate_event(
                    {"name": control["name"], "data": choice["data"]}, manifest,
                ))
                frame = validate_frame(provider.update(NOW), manifest, SESSION, NOW,
                                       previous_sequence=sequence)
                sequence = frame["sequence"]
        provider.stop("conformance completed")
        with self.assertRaises(RuntimeError):
            provider.update(NOW)


class VoiceTests(unittest.TestCase):
    def test_this_app_has_clear_voice_commands(self):
        phrases, warnings = review(create_provider().get_manifest())
        self.assertEqual(phrases, ["open counter app", "add one", "subtract one", "start over",
                                   "yellow numbers", "green numbers", "purple numbers"])
        self.assertEqual(warnings, [])

    def test_unclear_labels_are_reported(self):
        def button(label):
            return {"name": "x", "label": label, "kind": "button", "data": {}}
        manifest = {"display_name": "Demo app", "controls": [
            button("+10"), button("Go"), button("Next"), button("Stop listening"), button("Go back"), button("Add 10"), button("Add 20"), button("Show"), button("Show hint")]}
        text = "\n".join(review(manifest)[1])
        for part in ("display_name", '"+10"', '"Go" is very short', '"Stop listening" belongs to the mug', '"Go back" will reach this app', "same phrase", '"show" also starts'):
            self.assertIn(part, text)


if __name__ == "__main__":
    unittest.main()
