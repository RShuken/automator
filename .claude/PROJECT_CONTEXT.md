# Automator Project - Claude Reference Guide

**⚠️ READ THIS FILE FIRST when working on this project!**

This document contains critical context about the macOS screen monitoring and automation tool, including architecture decisions, implementation details, and common issues.

---

## Project Overview

A macOS automation tool that monitors screen regions for visual changes and executes automated actions. The key feature is **window tracking** - regions can follow specific application windows even when they move between monitors or resize.

**Location**: `/Users/shuken/AI/coding/automator`

**Main Entry Point**: `src/main.py`

**Run Command**: `./run.sh` or `source venv/bin/activate && python -m src.main`

---

## Core Architecture

### File Structure

```
automator/
├── src/
│   ├── main.py                 # Main CLI and workflow orchestration
│   ├── screen_monitor.py       # Screen capture, region monitoring, change detection
│   ├── automation_macro.py     # Action recording and playback
│   ├── profile_manager.py      # Profile persistence (JSON)
│   ├── region_selector.py      # PyQt5 GUI for region/click selection
│   └── window_tracker.py       # macOS Quartz window detection and tracking
├── profiles/                   # Saved automation profiles (JSON)
├── previews/                   # BEFORE/AFTER state images
├── monitoring_snapshots/       # Live comparison images during monitoring
└── .claude/                    # Context files for Claude (this file!)
```

### Key Dependencies

- **PyAutoGUI**: Mouse/keyboard control
- **Pillow (PIL)**: Screen capture and image processing
- **OpenCV (cv2)**: Template matching for change detection
- **PyQt5**: GUI overlays for region selection
- **pyobjc-framework-Quartz**: macOS window tracking (CRITICAL for window tracking feature)
- **pynput**: Alternative input control

---

## Window Tracking System

### How It Works

1. **Window Selection**: User explicitly selects which window to track from a list with visual highlighting
2. **Percentage-based Coordinates**: Region position and size stored as percentages of window dimensions
3. **Dynamic Updates**: Before each capture, region updates its absolute coordinates based on current window position
4. **Proportional Scaling**: When window resizes (e.g., moving between monitors), region scales proportionally
5. **Image Resizing**: Stored target/initial images automatically resize to match new region dimensions

### Critical Implementation Details

**File: `src/window_tracker.py`**

- `WindowTracker` class: Uses macOS Quartz framework to enumerate and locate windows
- `select_window_interactively()`: Shows list of windows with visual red-flash highlighting
- `WindowInfo` class: Stores window metadata (app name, title, ID, position, size)

**File: `src/screen_monitor.py:11-50`**

```python
class ScreenRegion:
    def __init__(self, ...,
                 window_app=None, window_title=None, window_id=None,
                 relative_x=None, relative_y=None,
                 relative_x_percent=None, relative_y_percent=None,
                 relative_width_percent=None, relative_height_percent=None,
                 original_window_width=None, original_window_height=None):
```

Key parameters:
- `relative_x/y`: Pixel offset from window's top-left (used when window doesn't resize)
- `relative_x_percent/y_percent`: Position as percentage (used when window resizes)
- `relative_width_percent/height_percent`: Region size as percentage (for scaling)
- `original_window_width/height`: Original dimensions to detect resizing

**File: `src/screen_monitor.py:73-133`**

The `_update_position_from_window()` method:
1. Gets current window position via WindowTracker
2. Detects if window has resized
3. If resized: Scales region proportionally using percentages AND resizes stored images
4. If not resized: Uses pixel offsets
5. Updates absolute screen coordinates

**CRITICAL**: When window resizes, stored `target_image` and `initial_image` MUST be resized using `cv2.resize()` or you'll get array broadcasting errors during comparison.

```python
# Lines 109-122
if self.target_image is not None:
    self.target_image = cv2.resize(self.target_image, (self.width, self.height))
if self.initial_image is not None:
    self.initial_image = cv2.resize(self.initial_image, (self.width, self.height))
```

### User Workflow

1. Main menu: "Enable window tracking? (y/n)"
2. If yes: Show window list with visual highlighting
3. User selects window (confirmed with red flash)
4. User draws region INSIDE that window
5. System calculates:
   - Pixel offsets from window origin
   - Percentage-based position and size
   - Stores original window dimensions
6. Region now tracks window automatically

---

## Multi-Monitor Support

### Coordinate Systems

- **Primary Monitor**: Usually (0, 0) at top-left
- **Secondary Monitors**: Can have negative X coordinates (left of primary) or positive (right of primary)
- **Example**: Monitor 1 at (0, 0), Monitor 2 at (-1920, 0), Monitor 3 at (1920, 0)

### Region Selector Positioning

**File: `src/region_selector.py:39-67`**

**CRITICAL FIX**: Overlay must appear on the SAME monitor as the target window

```python
if self.target_window:
    # Find which screen the target window is on
    window_center_x = self.target_window.x + self.target_window.width // 2
    window_center_y = self.target_window.y + self.target_window.height // 2

    for i in range(self.screen_count):
        screen_geom = desktop.screenGeometry(i)
        if (screen_geom.x() <= window_center_x < screen_geom.x() + screen_geom.width() and
            screen_geom.y() <= window_center_y < screen_geom.y() + screen_geom.height()):
            target_screen = i
            break

    if target_screen is not None:
        # Position overlay on that specific monitor
        screen_geom = desktop.screenGeometry(target_screen)
        self.setGeometry(screen_geom)
```

### Coordinate Conversion

**File: `src/region_selector.py:236-251`**

**CRITICAL**: Qt overlay uses LOCAL coordinates. Must convert to ABSOLUTE screen coordinates:

```python
def get_selection(self):
    if self.confirmed and self.selected_rect:
        overlay_pos = self.geometry()
        overlay_x = overlay_pos.x()  # Could be negative for secondary monitors!
        overlay_y = overlay_pos.y()

        # Convert local to absolute
        return {
            'x': self.selected_rect.x() + overlay_x,
            'y': self.selected_rect.y() + overlay_y,
            'width': self.selected_rect.width(),
            'height': self.selected_rect.height()
        }
```

**Why This Matters**: On a secondary monitor at (-1920, 0), if you select a region at local (100, 100) in the overlay, the absolute screen coordinates are (-1820, 100). Without the offset, you'd get (100, 100) which is on the wrong monitor!

---

## Change Detection

### Algorithm

Uses OpenCV template matching with `cv2.matchTemplate()` and `TM_CCOEFF_NORMED`:

**File: `src/screen_monitor.py:172-192`**

```python
def compare_images(self, img1, img2, threshold=0.95):
    # Convert to grayscale
    gray1 = cv2.cvtColor(img1, cv2.COLOR_RGB2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_RGB2GRAY)

    # Template matching
    result = cv2.matchTemplate(gray1, gray2, cv2.TM_CCOEFF_NORMED)
    similarity = result[0][0]  # Returns 0.0 to 1.0

    return similarity
```

### Monitoring Loop

**File: `src/main.py` (in `start_monitoring()` function)**

```python
while True:
    current = profile.region.capture()

    # CRITICAL: Handle off-screen windows
    if current is None:
        time.sleep(0.5)
        continue

    # Compare current state to target state
    if profile.region.check_for_change(threshold=0.85, debug=True, save_snapshots=True):
        # Target state detected - execute automation!
        execute_automation(profile)
```

---

## Error Handling

### Off-Screen Window Crash (FIXED)

**Problem**: When window dragged off-screen, `ImageGrab.grab()` raises exception: "rect does not intersect any displays"

**Solution**: Graceful error handling in `capture()`

**File: `src/screen_monitor.py:51-71`**

```python
def capture(self):
    if self.is_window_relative:
        self._update_position_from_window()

    bbox = (self.x, self.y, self.x + self.width, self.y + self.height)

    try:
        screenshot = ImageGrab.grab(bbox=bbox)
        return np.array(screenshot)
    except (OSError, ValueError, Exception) as e:
        if "does not intersect any displays" in str(e) or "cannot identify image" in str(e):
            # Silently skip - window is off-screen
            return None
        else:
            print(f"\n⚠️  Warning: Could not capture region: {e}")
            return None
```

Monitoring loop checks for `None` and skips that iteration.

### Image Size Mismatch (FIXED)

**Problem**: "ValueError: could not broadcast input array from shape (57,52,3) into shape (39,35,3)"

**Root Cause**: Window resized, region scaled proportionally, but stored `target_image` and `initial_image` still had old dimensions

**Solution**: Automatically resize stored images when window resizes

**File: `src/screen_monitor.py:109-122`**

```python
if window_resized and self.relative_x_percent is not None:
    # Scale region
    self.width = int(window_width * self.relative_width_percent)
    self.height = int(window_height * self.relative_height_percent)

    # CRITICAL: Resize stored images to match
    if self.target_image is not None:
        self.target_image = cv2.resize(self.target_image, (self.width, self.height))
    if self.initial_image is not None:
        self.initial_image = cv2.resize(self.initial_image, (self.width, self.height))
```

---

## Common Issues and Solutions

### Issue: Window tracking not working

**Symptom**: Region doesn't follow window when it moves

**Check**:
1. Is `window_app` set in ScreenRegion?
2. Are percentage-based coordinates calculated? (Check `relative_x_percent` is not None)
3. Is WindowTracker finding the window? (Check console for warnings)

**Debug**:
```python
print(f"Window tracking enabled: {region.is_window_relative}")
print(f"Window app: {region.window_app}")
print(f"Percentages: {region.relative_x_percent}, {region.relative_y_percent}")
```

### Issue: Region selector on wrong monitor

**Symptom**: Overlay appears on primary monitor when window is on secondary

**Check**: `src/region_selector.py:39-67` - monitor detection logic

**Solution**: Already implemented! Overlay detects which monitor contains target window.

### Issue: Coordinates wrong on secondary monitor

**Symptom**: Warning "NOT inside the chosen window!" despite correct selection

**Check**: `src/region_selector.py:236-251` - coordinate conversion in `get_selection()`

**Solution**: Already implemented! Adds overlay offset to convert local → absolute coordinates.

### Issue: Window list missing windows

**Symptom**: Expected windows not appearing in selection list

**Check**: `src/window_tracker.py:80-123` - filtering logic

**Current Filter**:
- Skip windows < 50x50 pixels
- Skip system apps: "Window Server", "Dock", "SystemUIServer"
- Skip Python process itself

**Solution**: Filter is intentionally permissive. Only add to system_apps list if truly needed.

### Issue: Automation not triggering

**Check**:
1. Similarity threshold (default 0.85 = 85%)
2. Are BEFORE and AFTER states different enough? (Check preview images)
3. Is window off-screen? (Check for None captures)

**Debug**: Enable debug mode in monitoring:
```python
profile.region.check_for_change(threshold=0.85, debug=True, save_snapshots=True)
```

Check `monitoring_snapshots/comparison_*.png` to see visual comparison.

---

## macOS Permissions

Required permissions:
1. **Screen Recording**: For ImageGrab.grab()
2. **Accessibility**: For PyAutoGUI mouse/keyboard control

**Where to Grant**: System Preferences > Security & Privacy > Privacy

---

## Development Notes

### Testing Window Tracking

1. Create a test automation profile with window tracking enabled
2. Move window to different positions - region should follow
3. Move window to different monitor - region should follow
4. Resize window (manually or by moving to monitor with different resolution) - region should scale
5. Drag window partially off-screen - should pause monitoring gracefully (no crash)

### Adding New Window Tracking Features

If adding new window tracking features:

1. Update `WindowInfo` class in `src/window_tracker.py` if storing new metadata
2. Update `ScreenRegion.__init__()` in `src/screen_monitor.py` if adding new parameters
3. Update `ScreenRegion.to_dict()` and `from_dict()` for persistence
4. Update profile JSON structure in `src/profile_manager.py`

### Visual Debugging

Enable snapshots during monitoring:
```python
region.check_for_change(threshold=0.85, debug=True, save_snapshots=True)
```

This creates:
- `monitoring_snapshots/current_*.png` - Live capture
- `monitoring_snapshots/comparison_*.png` - Side-by-side with diff highlighting

---

## Key Code Sections Reference

### Window Selection Flow

**File**: `src/main.py` (in `create_new_profile()`)

```python
# 1. Ask about window tracking
use_window_tracking = input("Enable window tracking? (y/n, default=n): ").strip().lower() == 'y'

# 2. If yes, show window list with visual highlighting
window_info = None
if use_window_tracking:
    from .window_tracker import select_window_interactively
    window_info = select_window_interactively()

    if window_info:
        print("Now select the region INSIDE this window that you want to monitor.")
        input("Press Enter when ready to select region...")

# 3. Select region (overlay appears on correct monitor)
region_coords = select_region(target_window=window_info if use_window_tracking else None)

# 4. Calculate percentage-based coordinates
if use_window_tracking and window_info:
    relative_x = region_coords['x'] - window_info.x
    relative_y = region_coords['y'] - window_info.y

    relative_x_percent = relative_x / window_info.width
    relative_y_percent = relative_y / window_info.height
    relative_width_percent = region_coords['width'] / window_info.width
    relative_height_percent = region_coords['height'] / window_info.height

    # 5. Create ScreenRegion with all tracking parameters
    region = ScreenRegion(
        x=region_coords['x'],
        y=region_coords['y'],
        width=region_coords['width'],
        height=region_coords['height'],
        name=profile_name,
        window_app=window_info.app_name,
        window_title=window_info.window_title,
        window_id=window_info.window_id,
        relative_x=relative_x,
        relative_y=relative_y,
        relative_x_percent=relative_x_percent,
        relative_y_percent=relative_y_percent,
        relative_width_percent=relative_width_percent,
        relative_height_percent=relative_height_percent,
        original_window_width=window_info.width,
        original_window_height=window_info.height
    )
```

### Window Position Update Logic

**File**: `src/screen_monitor.py:73-133`

```python
def _update_position_from_window(self):
    tracker = WindowTracker()
    window_pos = tracker.get_window_position(
        self.window_app,
        self.window_title,
        fallback_id=self.window_id
    )

    if window_pos:
        window_x, window_y, window_width, window_height = window_pos

        # Check if window resized
        window_resized = (
            self.original_window_width and self.original_window_height and
            (window_width != self.original_window_width or
             window_height != self.original_window_height)
        )

        if window_resized and self.relative_x_percent is not None:
            # Use percentage-based scaling
            old_width, old_height = self.width, self.height
            self.x = window_x + int(window_width * self.relative_x_percent)
            self.y = window_y + int(window_height * self.relative_y_percent)
            self.width = int(window_width * self.relative_width_percent)
            self.height = int(window_height * self.relative_height_percent)

            # Resize stored images
            if self.target_image is not None:
                self.target_image = cv2.resize(self.target_image, (self.width, self.height))
            if self.initial_image is not None:
                self.initial_image = cv2.resize(self.initial_image, (self.width, self.height))
        else:
            # Use pixel offsets
            self.x = window_x + self.relative_x
            self.y = window_y + self.relative_y
```

---

## Git Workflow

All changes should be committed with descriptive messages following this pattern:

```bash
git add .
git commit -m "Brief description of what changed

Detailed explanation:
- What was fixed or added
- Why it was necessary
- How it works

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

## Testing Checklist

When making changes to window tracking or monitoring:

- [ ] Create test profile with window tracking enabled
- [ ] Move window horizontally - region follows?
- [ ] Move window vertically - region follows?
- [ ] Move window to secondary monitor - region follows?
- [ ] Resize window manually - region scales proportionally?
- [ ] Move window between monitors with different resolutions - region scales?
- [ ] Drag window off-screen - monitoring pauses gracefully?
- [ ] Bring window back on-screen - monitoring resumes?
- [ ] Close and reopen window - automation still works?
- [ ] Check preview images in `previews/` folder
- [ ] Check comparison images in `monitoring_snapshots/` folder

---

## User's Stated Goals

The user wants to:
1. Monitor specific screen regions for visual changes
2. Have those regions follow application windows as they move
3. Support multi-monitor setups seamlessly
4. Execute automated actions (clicks, keystrokes) when triggers are detected
5. Create reusable automation profiles

All of these goals are now implemented and working!

---

## Important Notes

1. **Window Tracking is Opt-In**: Default behavior is fixed screen coordinates. User must explicitly enable window tracking during profile creation.

2. **Quartz Framework is macOS-Only**: Window tracking only works on macOS via pyobjc-framework-Quartz. Linux/Windows would need different implementations.

3. **Image Resizing is Automatic**: Stored images resize with window - no user action required.

4. **Off-Screen Handling is Graceful**: Monitoring pauses when window is off-screen, resumes when window comes back.

5. **Multi-Monitor is Fully Supported**: Overlay appears on correct monitor, coordinates convert properly, window tracking works across all displays.

---

**END OF REFERENCE GUIDE**

*Last updated: January 2025*
*All features tested and working on macOS*
