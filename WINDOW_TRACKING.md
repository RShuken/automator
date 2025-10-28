# Window Tracking Feature

## Overview

Window tracking allows your automation to **follow a window** as it moves around the screen. Instead of monitoring a fixed screen position, the automation tracks a specific window and adjusts automatically when the window moves.

## How It Works

### Traditional (Fixed Screen Position)
```
Screen coordinate (500, 300) ← Monitor this exact spot
    ↓
If window moves → Automation breaks ❌
```

### With Window Tracking
```
Window "Safari" + Offset (50, 100) ← Monitor relative to window
    ↓
Window moves → Region moves with it ✓
```

## Benefits

✓ **Move window anywhere** - Drag window to different position, automation still works
✓ **Multi-monitor support** - Move window to different screen, automation follows
✓ **Survives window resizing** - As long as relative position inside window remains valid
✓ **More reliable** - No need to position window exactly the same each time

## When to Use Window Tracking

### ✓ Good Use Cases:
- Monitoring application-specific UI elements
- Automating workflows in specific apps
- Working with movable windows
- Multi-monitor setups

### ✗ Not Recommended:
- Monitoring screen-wide changes (taskbar, menu bar)
- System notifications
- Full-screen applications
- When monitoring multiple windows at once

## How to Enable

During profile creation, after selecting a region:

```
🪟 Window Tracking Available!
============================================================
The selected region is inside a window. Enable window tracking?

Benefits:
  ✓ Region moves with the window
  ✓ Works if window is dragged to different screen
  ✓ Works if window is moved around

Without tracking:
  • Region stays at fixed screen position
  • If window moves, automation breaks

Enable window tracking? (y/n, default=y):
```

**Default is YES** - Just press Enter to enable.

## Technical Details

### What Gets Tracked

1. **Application Name** - e.g., "Safari", "TextEdit", "Terminal"
2. **Window Title** - e.g., "Untitled Document", "GitHub - Mozilla Firefox"
3. **Window ID** - Internal macOS window identifier
4. **Relative Position** - X and Y offset from window's top-left corner

### How Position is Calculated

1. **During Setup:**
   ```
   Screen position: (500, 300)
   Window position: (400, 200)
   Relative offset: (100, 100) ← Stored in profile
   ```

2. **During Monitoring:**
   ```
   Find window: "Safari"
   Window now at: (800, 400)
   Calculate screen position: (800+100, 400+100) = (900, 500)
   Capture at: (900, 500)
   ```

### Window Lookup Strategy

The system tries multiple methods to find the window:

1. **Primary:** App name + Window title (exact match)
2. **Fallback 1:** App name only (if title changed)
3. **Fallback 2:** Window ID (if app name changed)

If window isn't found, uses last known position and shows warning.

## Profile Storage

Window tracking info is stored in the profile JSON:

```json
{
  "name": "Auto-click OK",
  "region": {
    "x": 500,
    "y": 300,
    "width": 200,
    "height": 100,
    "window_app": "Safari",
    "window_title": "GitHub — Mozilla Firefox",
    "window_id": 12345,
    "relative_x": 100,
    "relative_y": 100
  }
}
```

## Examples

### Example 1: Safari Dialog Box

**Scenario:** Auto-dismiss privacy popup in Safari

1. Open Safari
2. Create profile, select region around popup
3. Enable window tracking (default yes)
4. Result: Even if you move Safari to second monitor, automation still finds the popup

### Example 2: TextEdit Button

**Scenario:** Auto-click "Save" button in TextEdit

1. Open TextEdit with save dialog
2. Select region around "Save" button
3. Enable window tracking
4. Result: Works even if you drag TextEdit window around

### Example 3: Terminal Command Output

**Scenario:** Monitor terminal for specific output

1. Open Terminal
2. Select region where output appears
3. Enable window tracking
4. Result: Terminal can be moved anywhere, monitoring continues

## Troubleshooting

### Window Not Found Warning

```
⚠️  Warning: Cannot find window 'Safari' - using last known position
```

**Causes:**
- Window was closed
- Application quit
- Window title changed significantly
- App is hidden or minimized

**Solutions:**
- Make sure target window is visible
- Don't minimize or hide the window
- If title changes often, the app name fallback will still work

### Automation Not Triggering After Moving Window

**Check:**
1. Window is still open and visible
2. Relative region is still valid (window wasn't resized too small)
3. Enable debug mode to see if region is being captured

### Wrong Window Being Tracked

**Causes:**
- Multiple windows with same app name
- Window title matched different window

**Solution:**
- Close duplicate windows
- Make window titles more distinct
- Recreate profile with specific window

## Limitations

1. **macOS Only** - Uses macOS Quartz framework
2. **Requires Window Visibility** - Window must be on screen (not minimized)
3. **No Fullscreen Support** - Fullscreen apps don't have standard window tracking
4. **Relative Position Must Stay Valid** - If window shrinks, relative position might be outside bounds

## API Reference

### WindowTracker Class

```python
from src.window_tracker import WindowTracker

tracker = WindowTracker()

# Get all windows
windows = tracker.get_all_windows()

# Find window at point
window = tracker.find_window_at_point(x=500, y=300)

# Find by app and title
window = tracker.find_window_by_app_and_title("Safari", "GitHub")

# Get current position
pos = tracker.get_window_position("Safari", "GitHub")
# Returns: (x, y, width, height) or None
```

### ScreenRegion with Window Tracking

```python
from src.screen_monitor import ScreenRegion

# Create window-relative region
region = ScreenRegion(
    x=500, y=300,  # Initial absolute position
    width=200, height=100,
    window_app="Safari",
    window_title="GitHub",
    window_id=12345,
    relative_x=100,  # Offset from window's top-left
    relative_y=100
)

# Capture automatically updates position
image = region.capture()  # Finds window, calculates position, captures
```

## Future Enhancements

Potential improvements for future versions:

- [ ] Support for minimized windows
- [ ] Track window even when behind other windows
- [ ] Support for fullscreen applications
- [ ] Auto-bring window to front when triggering
- [ ] Support for window-relative click coordinates
- [ ] Handle window resize events more gracefully
