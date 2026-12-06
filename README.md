# SKULL BONK

A cute low-poly 3D survivor game for the browser, built with three.js and Blender. Play a skeleton that fights on its own and hold out against waves of monsters. No install, runs on PC and mobile.

**Play:** https://felix-hwang.github.io/skull-bonk/

![SKULL BONK](img/social.png)

## Overview

- Survive 10 minutes against 10 monster types, then defeat the final boss, the Furious Goblin King, to win.
- 9 weapons with 6 evolutions, 20 items, sky-drop chests and shrines make every run different.
- Spend the soul shards you earn at the Soul Altar for permanent upgrades.
- Available in English, Korean, Simplified Chinese and Malay.

## Rules

- Your skeleton attacks the nearest enemy automatically. You only move, jump and dodge.
- Defeated enemies drop gems. Collect them to level up, then pick a new weapon or stat boost. You can reroll or banish cards.
- Max a weapon to level 5 and find its partner item in a chest to evolve it.
- Watch for red rings: they warn of boss slams, charging enemies and enemy rings closing in on you. Leave the circle before it hits.
- Shrines offer a blessing, a challenge or healing.
- You lose when your HP reaches zero. Soul shards are kept even if you lose or give up.
- Win by surviving until 10:00 and defeating the final boss. After that you can keep going in Endless mode.

## How to play

| | Controls |
| --- | --- |
| PC | WASD move, mouse drag or Q/E camera, wheel zoom, SPACE jump (press again in the air to double jump), ESC or P pause |
| Mobile | Drag the left side to move, drag the right side for the camera, use the jump button, tap ❚❚ to pause |

Open the site and press **Play**.

To run it locally:

```powershell
uv run --no-project python tools/build_site.py
uv run --no-project python -m http.server 8766 -d _site
```
