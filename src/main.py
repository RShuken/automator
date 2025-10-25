"""
Main Automator Application
Coordinates all components and provides CLI interface
"""
import sys
import time
import threading
from .screen_monitor import ScreenRegion, ScreenMonitor
from .automation_macro import AutomationMacro, Action, ActionType, MacroRecorder
from .profile_manager import ProfileManager, AutomationProfile
from .region_selector import select_region


class Automator:
    """Main application controller"""

    def __init__(self):
        self.profile_manager = ProfileManager()
        self.screen_monitor = ScreenMonitor()
        self.monitoring_thread = None
        self.running = False

    def create_new_profile(self):
        """Interactive profile creation"""
        print("\n=== Create New Automation Profile ===")

        # Get profile name
        name = input("Profile name: ").strip()
        if not name:
            print("Profile name is required")
            return

        profile = AutomationProfile(name=name)

        # Select screen region
        print("\nSelect the screen region to monitor...")
        print("(Draw a rectangle on your screen, press ESC to cancel)")
        time.sleep(2)  # Give user time to read

        region_coords = select_region()

        if not region_coords:
            print("Region selection cancelled")
            return

        profile.region = ScreenRegion(
            x=region_coords['x'],
            y=region_coords['y'],
            width=region_coords['width'],
            height=region_coords['height'],
            name=f"{name} Region"
        )

        print(f"Region selected: {region_coords}")

        # Capture initial state
        input("\nPosition the window to the INITIAL state, then press Enter...")
        profile.region.set_initial_state()

        # Capture target state
        input("Position the window to the TARGET state (when automation should trigger), then press Enter...")
        profile.region.set_target_state()

        # Create macro
        print("\n=== Create Automation Macro ===")
        print("Choose an option:")
        print("1. Create macro manually")
        print("2. Record macro from actions")

        choice = input("Enter choice (1 or 2): ").strip()

        if choice == "2":
            profile.macro = self.record_macro(name)
        else:
            profile.macro = self.create_manual_macro(name)

        # Save profile
        self.profile_manager.add_profile(profile)
        self.profile_manager.save_profile(profile)

        print(f"\nProfile '{name}' created successfully!")

    def create_manual_macro(self, name):
        """Create a macro manually by entering actions"""
        macro = AutomationMacro(f"{name} Macro")

        print("\nAdd actions to the macro (type 'done' when finished):")
        print("Available actions: click, type, wait")

        while True:
            action_type = input("\nAction type (click/type/wait/done): ").strip().lower()

            if action_type == "done":
                break

            if action_type == "click":
                x = int(input("X coordinate: "))
                y = int(input("Y coordinate: "))
                action = Action(ActionType.MOUSE_CLICK, x=x, y=y)
                macro.add_action(action)
                print(f"Added click at ({x}, {y})")

            elif action_type == "type":
                text = input("Text to type: ")
                action = Action(ActionType.KEY_TYPE, text=text)
                macro.add_action(action)
                print(f"Added type action: '{text}'")

            elif action_type == "wait":
                duration = float(input("Wait duration (seconds): "))
                action = Action(ActionType.WAIT, duration=duration)
                macro.add_action(action)
                print(f"Added wait for {duration}s")

            else:
                print("Unknown action type")

        return macro

    def record_macro(self, name):
        """Record a macro from user actions"""
        macro = AutomationMacro(f"{name} Macro")
        recorder = MacroRecorder()

        print("\nPrepare to record your actions...")
        print("Press Enter to START recording")
        input()

        recorder.start_recording()

        print("Recording... Press Enter to STOP")
        input()

        actions = recorder.stop_recording()

        for action in actions:
            macro.add_action(action)

        return macro

    def list_profiles(self):
        """List all available profiles"""
        profiles = self.profile_manager.list_profiles()

        if not profiles:
            print("\nNo profiles found.")
            return

        print("\n=== Available Profiles ===")
        for i, profile_file in enumerate(profiles, 1):
            print(f"{i}. {profile_file}")

    def load_and_start_monitoring(self):
        """Load profiles and start monitoring"""
        self.profile_manager.load_all_profiles()

        enabled_profiles = self.profile_manager.get_enabled_profiles()

        if not enabled_profiles:
            print("No enabled profiles found")
            return

        print(f"\nStarting monitoring for {len(enabled_profiles)} profile(s)...")

        # Set up monitoring
        for profile in enabled_profiles:
            if profile.region:
                self.screen_monitor.add_region(profile.region)

        # Start monitoring in separate thread
        self.running = True
        self.monitoring_thread = threading.Thread(
            target=self._monitor_loop,
            args=(enabled_profiles,)
        )
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()

        print("Monitoring active. Press Ctrl+C to stop.")

        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping monitoring...")
            self.running = False
            if self.monitoring_thread:
                self.monitoring_thread.join()

    def _monitor_loop(self, profiles):
        """Main monitoring loop"""
        while self.running:
            for profile in profiles:
                if not profile.region or not profile.macro:
                    continue

                # Check if target state is detected
                if profile.region.check_for_change():
                    print(f"\n[{time.strftime('%H:%M:%S')}] Trigger detected: {profile.name}")

                    # Execute the macro
                    try:
                        profile.macro.execute()
                    except Exception as e:
                        print(f"Error executing macro: {e}")

                    # Reset to avoid repeated triggers
                    time.sleep(2)

            time.sleep(0.5)  # Check every 0.5 seconds

    def run_cli(self):
        """Run the CLI interface"""
        print("=== Automator - Screen Monitoring & Automation ===")

        while True:
            print("\n--- Main Menu ---")
            print("1. Create new automation profile")
            print("2. List profiles")
            print("3. Start monitoring")
            print("4. Exit")

            choice = input("\nEnter choice: ").strip()

            if choice == "1":
                self.create_new_profile()
            elif choice == "2":
                self.list_profiles()
            elif choice == "3":
                self.load_and_start_monitoring()
            elif choice == "4":
                print("Goodbye!")
                break
            else:
                print("Invalid choice")


def main():
    """Entry point for the application"""
    automator = Automator()
    automator.run_cli()


if __name__ == "__main__":
    main()
