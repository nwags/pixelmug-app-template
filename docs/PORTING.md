# From Counter to your first screen

Run the [preview](../README.md). Click the pixel display. The value should go from 0 to 1. Stop the preview with Ctrl+C.

## Change one label

In `provider.py`, change the first control label from `Add one` to `Count up`. Keep its name and data unchanged. In `test_provider.py`, change the expected phrase from `add one` to `count up`. In the project directory, regenerate the manifest and check the result.

**Command 1**

```bash
python3 -I -B write_manifest.py &&
python3 -I -B check_voice.py &&
python3 -I -B -m unittest discover -s . -p 'test_*.py' &&
python3 -I -B preview.py
```

Click **Count up**, then click the picture. You should see 2. The voice check lists possible phrases. It does not turn on the microphone or test speech recognition.

## Bring one feature from your app

1. Give the copy its own stable ID and display name before registering it. Keep the existing project in its own repo. Start with a sample value.
2. Choose one useful action. A calendar might advance one day. A quote display might select the next entry. Make that button the first control. Keep the control name, input events and handler in sync.
3. Store the selected item in the provider. Draw it in `_draw` and describe it in the text field. Keep setup and cleanup in `start` and `stop`. Leave the SDK untouched.
4. Update the expected phrases and app tests, then rerun the command. Try reopening the preview. See [app rules](APP_RULES.md) and [voice and touch](VOICE_AND_TOUCH.md).

If the manifest test fails, check that you ran the writer after your last edit. If the SDK check fails, restore a trusted copy. If the browser does not open, use `python3 -I -B preview.py --no-browser` and open the printed address locally.
