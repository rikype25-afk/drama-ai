# Character Assets

Store one folder per character, keyed by immutable character ID.

Example local layout:

```text
assets/characters/
  CHAR-001/
    bible.json
    references/
      front-neutral.png
      three-quarter.png
      side-profile.png
      back-view.png
      expression-sheet.png
      full-body-sheet.png
    provenance.md
```

Keep large generated media and model weights out of Git. The canonical character bible and lightweight, rights-cleared reference assets may be versioned when appropriate. Never add private personal images or credentials without explicit authorization.

The character's approved bible version must be recorded in every shot manifest. A scene cannot pass continuity review if the character ID or reference version is missing.
