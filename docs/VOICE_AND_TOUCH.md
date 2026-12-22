# Voice and touch

You don't write any voice or touch code. PMC builds both from the names and labels in your manifest.

## Touch

| Touch | In your app |
| --- | --- |
| Tap | Uses your **first control**. If that is a list of choices, each tap moves to the next one. |
| Double-tap | Leaves your app |
| Press and hold | Leaves PMC; the mug itself handles this one |

Design for one tap. A game that needs left and right is hard to play by touch, and quick taps can be read as a double-tap. Buttons and choices also appear in PMC on the computer, so people can use those instead.

## Voice

- Your `display_name` becomes "open … app", without words such as *demo*, *template* and *app*.
- Each button label and each choice label becomes a command.
- A label such as `Start / turn right` becomes two commands.

While your app is open, its words come first. People say "Hey Mug" to speak to the mug itself, such as "Hey Mug, go back".

## Choosing good labels

1. Use ordinary English words. Invented names and abbreviations are often left out. An app whose name isn't known can still be opened by its place in the menu.
2. Prefer two or three syllables. "Add one" is easier to hear than "Add".
3. Make labels sound different, and don't start one with another. "Next" and "Next page" make both slower.
4. Write numbers as words. Digits and symbols are ignored, so `+10` and `+20` sound the same to PMC.
5. Avoid "Go back" and "Go home". If you use them, people must say "Hey Mug" first to leave your app.
6. "Stop listening" and "Hey Mug" always belong to the mug.

Run `python3 check_voice.py` to see your commands and any problems with them.

## Limits

Voice is US English only and is too slow for fast games. Your app never receives sound or other speech, and it isn't told whether a command came from voice, touch or a button.
