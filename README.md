# App template for PixelMug Companion

Make a small app for the PixelMug's 32×16 screen in Python. This template is a working counter that you change into your own app.

![The counter in the browser preview](docs/preview.png)

Apps made with it run on your computer. **PixelMug Companion (PMC)** shows them on the mug and adds touch, voice and buttons. PMC isn't public yet, so the template has a browser preview. You can build and try an app without PMC or a mug.

> This is an early, experimental version, and the app format may change. It is an independent project, not an official PixelMug product.

## Try it

You need Python 3.10 or newer. There is nothing else to install to try it.

```bash
git clone https://github.com/nwags/pixelmug-app-template.git
cd pixelmug-app-template
python3 preview.py
```

Your browser opens the counter. Click the screen to tap the mug, or use the buttons.

## Make your own app

1. Open `provider.py`. Give your app its own `id` and `display_name` in `MANIFEST`.
2. Change the `controls`. Put the main action first, because a tap on the mug uses it.
3. Change what `handle_event` does and what `_draw` shows.
4. If the owner needs to choose something, such as a place, add [settings](docs/APP_RULES.md#settings). PMC draws the form.
5. Stop the preview with Ctrl+C and start it again. If something is wrong, the page says what.
6. Run the checks below.

```bash
python3 write_manifest.py
python3 check_voice.py
python3 -m unittest discover -s . -p 'test_*.py'
```

`test_provider.py` lists the counter's voice commands. Replace them with yours.

[App rules](docs/APP_RULES.md) explains the methods, the picture and the limits. [Voice and touch](docs/VOICE_AND_TOUCH.md) explains how labels become voice commands. For a fuller example, see the [Radar app](https://github.com/nwags/pixelmug-radar).

## Use it with PMC

Register the app once:

```bash
python3 install_app.py --publisher "Your Name"
```

PMC then lists it under **New apps on this computer**, with your name marked as not verified. Nothing runs until the owner selects **Allow**. After that, PMC starts the app itself whenever it's opened, on the computer or on the mug, and talks to it over a pipe: no port, key or connection file. If the app's details or manifest change, PMC asks again. Remove it with `python3 install_app.py --remove`.

On Linux, PMC runs apps from other developers in a sandbox (bubblewrap: `sudo apt install bubblewrap`). The app can read its own folder, write only to its data folder, and reach the internet only if it asks. To ask, put `"network"` in `PERMISSIONS` in `install_app.py`. Use `app_descriptor.data_folder(app_id)` from the SDK for files the app keeps.

For an app that PMC can't start itself, such as a long-running service, `python3 launch_provider.py --output-dir ./my-runtime` writes a connection file to add in PMC instead. That needs Linux and `openssl`, and the file holds a temporary key, so don't share it.

## What's here

| File | What it's for |
| --- | --- |
| `provider.py` | Your app |
| `preview.py`, `preview.html` | The browser preview |
| `check_voice.py` | Shows your voice commands and warns about unclear ones |
| `write_manifest.py` | Updates `provider-manifest.json` after you change the manifest |
| `install_app.py` | Registers the app with PMC, or removes it |
| `launch_provider.py` | Starts the app for PMC: over a pipe, or with a connection file |
| `vendor/provider_sdk` | The connection code shared by all apps; don't edit it |

## License

[MIT](LICENSE). You can use, change and share this, including in your own products, if you keep the license notice.
