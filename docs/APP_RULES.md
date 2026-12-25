# App rules

The SDK checks these rules, and the preview tells you when one is broken.

## Your app

`provider.py` has a `create_provider()` function that returns an object with five methods:

| Method | When it is called | What it does |
| --- | --- | --- |
| `get_manifest()` | Before the app is opened | Returns the app's name, controls and other details. Do no other work here. |
| `start(context)` | When someone opens the app | Keeps `context["session_id"]` and sets up the app |
| `update(now_ms)` | About ten times a second | Returns the current picture |
| `handle_event(event)` | When a control is used | Changes the app; `update` is called right after |
| `stop(reason)` | When the app closes | Stops anything the app started |

Each call must finish within two seconds or the app is stopped. Aim for well under 100 ms in `update`. Do slow work, such as reading a website, in a background thread.

## The picture

- 32 pixels wide and 16 high, sent as 512 numbers, left to right and top to bottom.
- Each number is a color from `0x000000` to `0xFFFFFF`.
- `sequence` goes up by one each time. `expires_at_ms` is at most 3000 after `observed_at_ms`.
- `status.state` is `fresh`, `stale`, `no-data` or `clock-unknown`. Don't show old information as `fresh`.
- `text` is optional: a title and up to 2000 characters, shown on the computer.
- `data_classification` is the manifest's. A `public` app may mark a picture `synthetic` when it shows made-up data.
- The manifest never changes while the app runs. PMC compares it with the version the owner allowed and stops an app that differs. Use settings for anything the owner chooses.

## The controls

- Up to 12 controls. Each is a `button`, or a `select` with up to 12 choices.
- A control sends exactly the `data` written in the manifest. Anything else is refused.
- A tap on the mug uses the first control, so put the main action first.

## Settings

An app can ask the owner for up to eight settings, such as a place or a units choice. Declare them in the manifest with the SDK's helpers, and PMC draws a **Settings** form on the app's card:

```python
from provider_settings import choice, number, text, toggle

MANIFEST["settings"] = [
    choice("units", "Units", [("metric", "Metric"), ("imperial", "Imperial")]),
    number("latitude", "Latitude", minimum=-90, maximum=90, decimals=2, help="About 1 km."),
]
```

- Kinds: `toggle` (on or off), `number` (from `minimum` to `maximum`, with up to six `decimals`), `text` (one line, up to 200 characters) and `choice` (2 to 12 options). The first option is a choice's default.
- PMC checks what the owner types against the declaration, then sends it to the app. The SDK keeps the values in `settings.json` in the app's data folder, readable only by the owner. PMC keeps no copy, and settings never go to the mug.
- The SDK calls your provider's `apply_settings(values)` once at start and again after each change, even while the app is open. Numbers arrive as ordinary numbers, and a number or text with no default is `None` until the owner sets it.
- Raise `ValueError` in `apply_settings` to turn down a combination. Nothing is saved and PMC tells the owner.
- Settings are part of the manifest, so adding or changing one asks the owner to allow the app again.
- Settings are not for passwords, keys or private information.
- Try them without PMC: `python3 preview.py --set units=imperial`.

## Motion

An app can ask for the mug's tilt by putting `"motion"` in `capabilities`. While the app is open on a mug running Home 0.4.4 or later, PMC calls `handle_motion(self, x, y, z)` about ten times a second:

- Each value is the mug's acceleration in thousandths of g, from −8000 to 8000, in the display's frame: `x` toward the display's right, `y` toward the rim, `z` out of the display toward the viewer. Upright and still, `y` is about 1000. Tipping the rim to the right makes `x` negative; leaning the top toward the viewer makes `z` negative.
- The mug switches its sensor on only while such an app is open, and readings go only to that app.
- Readings can be dropped when the link is busy, but are never queued. Keep the newest one and draw from it in `update()`.
- Without `handle_motion`, the reading arrives in `handle_event` as `{"name": "motion", "data": {"x": …, "y": …, "z": …}}`.
- `motion` cannot be the name of a control.
- Asking for motion is part of the manifest, so adding it asks the owner to allow the app again.
- Try it without a mug: the browser preview's arrow keys and PMC's **Tilt** pad send the same values.

## How PMC runs your app

`install_app.py` writes a small descriptor into PMC's apps folder (on Linux, `~/.local/share/pixelmug/apps`). It names the app, the publisher, how to start it, its manifest file and its permissions. PMC shows it to the owner and starts it only after they allow it. It asks again whenever the descriptor or manifest changes.

PMC starts the app with `launch_provider.py --pipe` and sends one JSON request per line on standard input. The app answers each on one line of standard output. The SDK's `provider_pipe.serve()` handles this, and moves anything the app prints to the error stream. An app in another language only needs to follow the same lines:

```text
→ {"path": "/v1/start", "body": {"session_id": "…", "surface": {…}}}
← {"ok": true, "body": {…the first picture…}}
```

On Linux the app runs in a sandbox: read-only system files and app folder, one writable data folder (`PIXELMUG_DATA_DIR`, also its home), and no network unless it asked for `network`.

## Designing for different sessions

Start with public or simulated data and a single tap. Motion is optional. Apps never need microphone access for voice controls. Keep personal data and private services out of this exercise.

Allow for the app to close at any time. Older hosts or providers may stop after ten minutes. A capable host and SDK can negotiate the remaining mug time. See [compatibility](../COMPATIBILITY.md) for the limits.
