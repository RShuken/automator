# Action Types Reference

## Mouse Actions

### CLICK
**What it does:** Performs a complete mouse click (press button down, then immediately release)

**Technical details:**
- Mouse button pressed DOWN
- Mouse button released UP
- All in one quick action
- Default: LEFT mouse button
- This is a normal click, like clicking a button in any app

**NOT a click-and-hold** - The button is released immediately.

**Example:**
```python
Action(ActionType.MOUSE_CLICK, x=500, y=300)
```

This will:
1. Move mouse to position (500, 300)
2. Press left mouse button down
3. Release left mouse button up
4. Total duration: ~100ms (very fast)

**Options:**
- `button='left'` - Left click (default)
- `button='right'` - Right click (context menu)
- `button='middle'` - Middle click
- `clicks=1` - Single click (default)
- `clicks=2` - Double click

### DRAG (Not currently exposed in UI, but available in code)
**What it does:** Click-and-hold, move mouse, then release

**Technical details:**
- Press mouse button down
- Move to destination while holding
- Release mouse button
- Used for dragging windows, selecting text, etc.

---

## Keyboard Actions

### TYPE
**What it does:** Types text character by character, as if you're typing on the keyboard

**Technical details:**
- Each character is pressed and released
- Simulates real typing
- Default: 100ms between characters
- Includes special characters if your keyboard supports them

**Example:**
```python
Action(ActionType.KEY_TYPE, text="Hello World!")
```

This will type: `H` `e` `l` `l` `o` ` ` `W` `o` `r` `l` `d` `!`

**Options:**
- `interval=0.0` - Type as fast as possible
- `interval=0.1` - Default (100ms between keys)
- `interval=0.5` - Slow typing (500ms between keys)

### KEY_PRESS (Not currently exposed in UI, but available in code)
**What it does:** Press a single special key (Enter, Tab, Arrow keys, etc.)

**Technical details:**
- Press key down
- Release key up
- Used for special keys that aren't regular characters

---

## Timing Actions

### WAIT
**What it does:** Pause execution for a specified duration

**Technical details:**
- Simply waits (does nothing)
- Useful between actions
- No mouse or keyboard activity

**Example:**
```python
Action(ActionType.WAIT, duration=2.0)
```

This will wait for 2 seconds before continuing to the next action.

**Options:**
- `duration=0.5` - Wait half a second
- `duration=1.0` - Wait 1 second
- `duration=5.0` - Wait 5 seconds

---

## How Actions Are Executed

When a macro is triggered, actions execute in sequence:

```
Macro: "Auto-fill form"
  1. CLICK at (500, 300)     → Clicks the text field
  2. WAIT for 0.5 seconds    → Let field activate
  3. TYPE "john@example.com" → Fill in email
  4. CLICK at (600, 400)     → Click submit button
```

Each action completes before the next one starts.

---

## Safety Features

**Failsafe:**
- Move mouse to top-left corner (0, 0) to abort any action
- This is a PyAutoGUI safety feature

**Pause:**
- 100ms pause between each action
- Prevents actions from running too fast
- Can be configured in automation_macro.py

**Cooldown:**
- 2 second cooldown after trigger
- Prevents same trigger from firing repeatedly
- Gives time for state to change

---

## Common Questions

**Q: Why didn't my click work?**
A: Common reasons:
- Wrong coordinates (click happens at wrong location)
- Window moved after capturing coordinates
- Element wasn't clickable (disabled, hidden, etc.)
- Click happened too fast (add WAIT before click)

**Q: Can I click and drag?**
A: Not currently exposed in the UI, but you can add MOUSE_DRAG actions programmatically:
```python
Action(ActionType.MOUSE_DRAG, x=800, y=400, duration=1.0)
```

**Q: Can I hold down a key?**
A: Not with the current UI. KEY_TYPE and KEY_PRESS both press-and-release. For key holding, you'd need to use PyAutoGUI directly.

**Q: How accurate are the coordinates?**
A: Very accurate! The visual click capture records the exact pixel coordinates. However:
- Window must be in the same position
- Screen resolution must be the same
- UI elements must not have moved

---

## Testing Actions

Use the demo to test actions:
```bash
python demo_monitoring.py
```

The demo performs real clicks, typing, and other actions so you can see them work!
