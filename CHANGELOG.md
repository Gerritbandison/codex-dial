# Changes

## Native dial controls across chat types

- Detect empty composers with a gray send button in both themes.
- Drive the visible native slider with its arrow-key control so regular ChatGPT chats work too; retain effort shortcuts as a fallback.
- Recognize the thumb at both ends of the wider ChatGPT slider.
- Let dial clicks toggle the panel immediately after rotation.

Verified native open/close and effort changes in a regular ChatGPT chat and a Codex task.

## Native effort panel: theme and zoom support

- Match both dark- and light-theme control icons.
- Detect common app zoom factors and remember the successful scale.
- Scale the native button target and slider detection together.
- Avoid treating a plain white background as an already-open slider.
- Keep the existing dial direction, volume controls, and shortcut behavior.

Verified against the supplied light-theme reference, existing dark-theme captures, and the live app at 120% zoom. The adapter does not change the app theme or move the physical pointer.
