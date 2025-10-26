"""
Automation Macro Module
Handles recording and playback of mouse/keyboard actions
"""
import time
import pyautogui
from pynput import mouse, keyboard
from enum import Enum


class ActionType(Enum):
    """Types of automation actions"""
    MOUSE_CLICK = "mouse_click"
    MOUSE_MOVE = "mouse_move"
    MOUSE_DRAG = "mouse_drag"
    KEY_PRESS = "key_press"
    KEY_TYPE = "key_type"
    WAIT = "wait"


class Action:
    """Represents a single automation action"""

    def __init__(self, action_type, **kwargs):
        self.action_type = action_type
        self.params = kwargs

    def execute(self):
        """Execute this action"""
        if self.action_type == ActionType.MOUSE_CLICK:
            x = self.params.get('x')
            y = self.params.get('y')
            button = self.params.get('button', 'left')
            clicks = self.params.get('clicks', 1)

            if x is not None and y is not None:
                pyautogui.click(x, y, clicks=clicks, button=button)
            else:
                pyautogui.click(clicks=clicks, button=button)

        elif self.action_type == ActionType.MOUSE_MOVE:
            x = self.params['x']
            y = self.params['y']
            duration = self.params.get('duration', 0.0)
            pyautogui.moveTo(x, y, duration=duration)

        elif self.action_type == ActionType.MOUSE_DRAG:
            x = self.params['x']
            y = self.params['y']
            duration = self.params.get('duration', 0.0)
            button = self.params.get('button', 'left')
            pyautogui.dragTo(x, y, duration=duration, button=button)

        elif self.action_type == ActionType.KEY_PRESS:
            key = self.params['key']
            pyautogui.press(key)

        elif self.action_type == ActionType.KEY_TYPE:
            text = self.params['text']
            interval = self.params.get('interval', 0.0)
            pyautogui.write(text, interval=interval)

        elif self.action_type == ActionType.WAIT:
            duration = self.params['duration']
            time.sleep(duration)

    def to_dict(self):
        """Convert action to dictionary for saving"""
        return {
            'type': self.action_type.value,
            'params': self.params
        }

    @classmethod
    def from_dict(cls, data):
        """Create action from dictionary"""
        action_type = ActionType(data['type'])
        return cls(action_type, **data['params'])


class AutomationMacro:
    """A sequence of actions to execute"""

    def __init__(self, name="Macro"):
        self.name = name
        self.actions = []

    def add_action(self, action):
        """Add an action to the macro"""
        self.actions.append(action)

    def clear_actions(self):
        """Clear all actions"""
        self.actions.clear()

    def execute(self):
        """Execute all actions in sequence"""
        print(f"Executing macro: {self.name}")
        for i, action in enumerate(self.actions):
            print(f"  Action {i + 1}/{len(self.actions)}: {action.action_type.value}")
            action.execute()
        print(f"Macro '{self.name}' completed")

    def to_dict(self):
        """Convert macro to dictionary for saving"""
        return {
            'name': self.name,
            'actions': [action.to_dict() for action in self.actions]
        }

    @classmethod
    def from_dict(cls, data):
        """Create macro from dictionary"""
        macro = cls(name=data['name'])
        for action_data in data['actions']:
            action = Action.from_dict(action_data)
            macro.add_action(action)
        return macro


class MacroRecorder:
    """Records user actions to create macros"""

    def __init__(self):
        self.recording = False
        self.actions = []
        self.start_time = None
        self.mouse_listener = None
        self.keyboard_listener = None

    def start_recording(self):
        """Start recording user actions"""
        self.recording = True
        self.actions.clear()
        self.start_time = time.time()
        print("Recording started...")

        # Mouse listener - daemon thread so it doesn't block exit
        self.mouse_listener = mouse.Listener(
            on_click=self._on_click,
            on_move=self._on_move,
            daemon=True
        )

        # Keyboard listener - daemon thread so it doesn't block exit
        self.keyboard_listener = keyboard.Listener(
            on_press=self._on_key_press,
            daemon=True,
            suppress=False  # Don't suppress keys - let them through to system
        )

        self.mouse_listener.start()
        self.keyboard_listener.start()

    def stop_recording(self):
        """Stop recording"""
        self.recording = False

        # Give listeners time to finish processing current events
        time.sleep(0.1)

        # Stop listeners without blocking
        if self.mouse_listener:
            self.mouse_listener.stop()
        if self.keyboard_listener:
            self.keyboard_listener.stop()

        # Wait for threads to finish with timeout to prevent hanging
        if self.mouse_listener:
            self.mouse_listener.join(timeout=1.0)
        if self.keyboard_listener:
            self.keyboard_listener.join(timeout=1.0)

        print(f"Recording stopped. {len(self.actions)} actions recorded.")
        return self.actions

    def _on_click(self, x, y, button, pressed):
        """Handle mouse click events"""
        if not self.recording or not pressed:
            return

        action = Action(
            ActionType.MOUSE_CLICK,
            x=x,
            y=y,
            button=button.name,
            clicks=1
        )
        self.actions.append(action)

    def _on_move(self, x, y):
        """Handle mouse move events"""
        # Only record significant moves (every 100ms)
        if not self.recording:
            return
        # TODO: Add move recording if needed

    def _on_key_press(self, key):
        """Handle keyboard events"""
        if not self.recording:
            return

        try:
            key_name = key.char
            action = Action(
                ActionType.KEY_TYPE,
                text=key_name
            )
        except AttributeError:
            # Special key
            key_name = key.name
            action = Action(
                ActionType.KEY_PRESS,
                key=key_name
            )

        self.actions.append(action)


# Safety settings for PyAutoGUI
pyautogui.FAILSAFE = True  # Move mouse to corner to abort
pyautogui.PAUSE = 0.1  # Pause between actions
