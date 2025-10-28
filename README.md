# Automator

A macOS screen monitoring and automation tool that watches for visual changes and executes automated actions.

## Features

- **Visual Screen Monitoring**: Select regions of your screen to monitor for changes
- **Window Tracking** 🆕: Regions follow windows as they move (works across monitors!)
- **Change Detection**: Uses image comparison to detect when screen state changes from initial to target state
- **Automation Macros**: Visually select click coordinates and create action sequences
- **Multiple Profiles**: Save and manage multiple automation profiles
- **Background Monitoring**: Runs continuously in the background checking for trigger conditions
- **Real-time Debug**: See live similarity percentages and visual comparison images

## Installation

1. Clone this repository
2. Install dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
./run.sh
```

Or manually:
```bash
source venv/bin/activate
python -m src.main
```

### Creating an Automation Profile

1. Choose "Create new automation profile" from the main menu
2. Enter a name for your profile
3. Select the screen region to monitor (draw a rectangle)
4. **Optional**: Enable window tracking (region follows window when it moves)
5. Capture the BEFORE state (how the region looks initially)
6. Capture the AFTER state (what triggers the automation)
7. Define actions using visual click capture or manual entry
8. Profile is saved automatically

**Window Tracking** allows your automation to follow a specific window even when it's moved to a different position or monitor. Just say "yes" when prompted during region selection! See [WINDOW_TRACKING.md](WINDOW_TRACKING.md) for details.

### Starting Monitoring

1. Choose "Start monitoring" from the main menu
2. All enabled profiles will be loaded
3. The tool will continuously check for target states
4. When detected, the associated macro will execute
5. Press Ctrl+C to stop monitoring

## macOS Permissions

This application requires the following permissions:

- **Screen Recording**: To capture screenshots
- **Accessibility**: To control mouse and keyboard

You'll be prompted to grant these permissions when you first run the application.

## Project Structure

```
automator/
├── src/
│   ├── __init__.py
│   ├── main.py                 # Main application and CLI
│   ├── screen_monitor.py       # Screen capture and change detection
│   ├── automation_macro.py     # Macro recording and playback
│   ├── profile_manager.py      # Profile saving/loading
│   ├── region_selector.py      # GUI for region selection
│   └── window_tracker.py       # Window tracking (macOS Quartz)
├── profiles/                   # Saved automation profiles
├── previews/                   # BEFORE/AFTER state images
├── monitoring_snapshots/       # Live comparison images
├── requirements.txt
├── run.sh
├── README.md
├── WINDOW_TRACKING.md          # Window tracking documentation
└── ACTION_TYPES.md             # Action types reference
```

## Safety Features

- **Failsafe**: Move mouse to screen corner to abort automation
- **Pause between actions**: 0.1s delay prevents too-fast execution
- **Manual approval**: Review profiles before enabling

## Example Use Cases

- Auto-click buttons when they appear
- Fill forms when specific windows open
- Respond to notifications
- Game automation
- Repetitive task automation

## Technical Details

- **PyAutoGUI**: Mouse/keyboard control
- **Pillow**: Image processing and screen capture
- **OpenCV**: Template matching for change detection
- **PyQt5**: Region selection GUI and visual overlays
- **Quartz (pyobjc)**: macOS window tracking and detection
- **pynput**: Alternative input control (macro recording disabled on macOS)
