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
from .region_selector import select_region, capture_click_location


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
        print("\nHow This Works:")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print("This tool watches a region of your screen and automatically")
        print("responds when it detects a visual change.")
        print("")
        print("Example: Auto-click 'OK' when a dialog appears")
        print("  1. Select where the dialog appears")
        print("  2. Show BEFORE: Screen without the dialog")
        print("  3. Show AFTER: Screen with the dialog visible")
        print("  4. Define what to do: Click the OK button")
        print("  → Done! It will auto-click OK whenever that dialog appears")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print("")

        # Get profile name
        name = input("Profile name: ").strip()
        if not name:
            print("Profile name is required")
            return

        profile = AutomationProfile(name=name)

        # Ask about window tracking FIRST
        print("\n" + "="*60)
        print("🪟 WINDOW TRACKING")
        print("="*60)
        print("Do you want this automation to track a specific window?")
        print()
        print("With window tracking:")
        print("  ✓ Region follows window when moved")
        print("  ✓ Works if window dragged to different monitor")
        print("  ✓ Works if window position changes")
        print()
        print("Without window tracking:")
        print("  • Region stays at fixed screen position")
        print("  • Window must stay in exact same place")
        print()
        track_choice = input("Enable window tracking? (y/n, default=n): ").strip().lower()
        use_window_tracking = track_choice == 'y'

        window_info = None
        if use_window_tracking:
            # Let user select which window to track
            from .window_tracker import select_window_interactively
            window_info = select_window_interactively()

            if not window_info:
                print("\n✓ Window tracking cancelled - using fixed screen position")
                use_window_tracking = False
            else:
                print("Now select the region INSIDE this window that you want to monitor.")
                print(f"Make sure the '{window_info.app_name}' window is visible!")
                print()
                input("Press Enter when ready to select region...")

        # Select screen region
        print("\n=== Select Screen Region ===")
        print("A selection overlay will appear.")
        print("Instructions:")
        print("  1. Click and drag to select a region")
        print("  2. Press ENTER to confirm your selection")
        print("  3. Press R to redraw if you made a mistake")
        print("  4. Press ESC to cancel")
        if use_window_tracking and window_info:
            print(f"\n⚠️  Select region inside '{window_info.app_name}' window!")
        print("\nPreparing overlay in 3 seconds...")
        time.sleep(3)  # Give user time to read

        # Pass window info to region selector so it appears on correct monitor
        region_coords = select_region(target_window=window_info if use_window_tracking else None)

        if not region_coords:
            print("\nRegion selection cancelled")
            return

        # Create region with or without window tracking
        if use_window_tracking and window_info:
            # Refresh window position (it might have moved)
            from .window_tracker import WindowTracker
            tracker = WindowTracker()
            current_window = tracker.find_window_by_id(window_info.window_id)

            if not current_window:
                print("\n⚠️  Warning: Could not find window, trying by name...")
                current_window = tracker.find_window_by_app_and_title(
                    window_info.app_name,
                    window_info.window_title
                )

            if current_window:
                window_info = current_window  # Use current position

            # Verify region is inside the window
            region_center_x = region_coords['x'] + region_coords['width'] // 2
            region_center_y = region_coords['y'] + region_coords['height'] // 2

            is_inside = (
                window_info.x <= region_center_x <= window_info.x + window_info.width and
                window_info.y <= region_center_y <= window_info.y + window_info.height
            )

            if not is_inside:
                print("\n⚠️  WARNING: Selected region is NOT inside the chosen window!")
                print(f"Window: ({window_info.x}, {window_info.y}) - ({window_info.x + window_info.width}, {window_info.y + window_info.height})")
                print(f"Region center: ({region_center_x}, {region_center_y})")
                print()
                cont = input("Continue anyway? (y/n): ").strip().lower()
                if cont != 'y':
                    print("Cancelled. Please try again and select region inside the window.")
                    return

            # Calculate relative coordinates (offset from window's top-left)
            relative_x = region_coords['x'] - window_info.x
            relative_y = region_coords['y'] - window_info.y

            # Calculate percentage-based coordinates for scaling when window resizes
            relative_x_percent = relative_x / window_info.width
            relative_y_percent = relative_y / window_info.height
            relative_width_percent = region_coords['width'] / window_info.width
            relative_height_percent = region_coords['height'] / window_info.height

            profile.region = ScreenRegion(
                x=region_coords['x'],
                y=region_coords['y'],
                width=region_coords['width'],
                height=region_coords['height'],
                name=f"{name} Region",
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

            print("\n" + "="*60)
            print(f"✓ Region selected: {region_coords['width']}×{region_coords['height']} at ({region_coords['x']}, {region_coords['y']})")
            print(f"✓ Tracking window: {window_info.app_name}")
            print(f"  Relative position: ({relative_x}, {relative_y}) from window's top-left")
            print(f"  Proportional tracking: {relative_x_percent*100:.1f}% from left, {relative_y_percent*100:.1f}% from top")
            print(f"  Region size: {relative_width_percent*100:.1f}% × {relative_height_percent*100:.1f}% of window")
            print("  → Region will scale automatically if window resizes")
            print("="*60)
        else:
            # Create without window tracking (fixed screen position)
            profile.region = ScreenRegion(
                x=region_coords['x'],
                y=region_coords['y'],
                width=region_coords['width'],
                height=region_coords['height'],
                name=f"{name} Region"
            )

            print("\n" + "="*60)
            print(f"✓ Region selected: {region_coords['width']}×{region_coords['height']} at ({region_coords['x']}, {region_coords['y']})")
            print("✓ Using fixed screen position (no window tracking)")
            print("="*60)

        # Capture initial state
        print("\n" + "█"*60)
        print("█" + " "*58 + "█")
        print("█  STEP 2 OF 4: CAPTURE BEFORE STATE" + " "*22 + "█")
        print("█" + " "*58 + "█")
        print("█"*60)
        print("Show what the selected region looks like BEFORE the change happens.")
        print("")
        print("Examples:")
        print("  • If watching for a dialog: Show screen WITHOUT the dialog")
        print("  • If watching for a button to enable: Show button DISABLED")
        print("  • If watching for text to appear: Show EMPTY area")
        print("")
        input("Arrange your screen to show the BEFORE state, then press Enter...")
        profile.region.set_initial_state()
        print("✓ BEFORE state captured")

        # Capture target state
        print("\n=== Step 3 of 4: Capture AFTER State (Trigger) ===")
        print("Show what the selected region looks like AFTER the change happens.")
        print("This is the visual trigger that will start your automation.")
        print("")
        print("Examples:")
        print("  • If watching for a dialog: Show screen WITH the dialog")
        print("  • If watching for a button to enable: Show button ENABLED")
        print("  • If watching for text to appear: Show text DISPLAYED")
        print("")
        input("Arrange your screen to show the AFTER state, then press Enter...")
        profile.region.set_target_state()
        print("✓ AFTER state captured")
        print("\n→ When the region changes from BEFORE to AFTER, automation will trigger")

        # Create macro
        print("\n=== Step 4 of 4: Define Actions ===")
        print("You've taught the system WHEN to trigger (BEFORE → AFTER change).")
        print("Now tell it WHAT TO DO when that happens.")
        print("")
        print("⚠️  Note: Macro recording is currently disabled due to macOS")
        print("    security restrictions. Please create actions manually.")
        print("")

        profile.macro = self.create_manual_macro(name)

        # Save profile
        self.profile_manager.add_profile(profile)
        self.profile_manager.save_profile(profile)

        print(f"\nProfile '{name}' created successfully!")

    def create_manual_macro(self, name):
        """Create a macro manually by entering actions"""
        macro = AutomationMacro(f"{name} Macro")

        print("\n" + "="*60)
        print("Add actions to the macro (type 'done' when finished)")
        print("="*60)
        print("Available actions:")
        print("  • click - Click at a location (visual selection)")
        print("  • type  - Type text")
        print("  • wait  - Pause for a duration")
        print("  • done  - Finish adding actions")
        print("="*60)

        while True:
            action_type = input("\nAction type (click/type/wait/done): ").strip().lower()

            if action_type == "done":
                break

            if action_type == "click":
                print("\nPreparing visual click capture...")
                print("A full-screen overlay will appear.")
                print("Simply click where you want the automation to click.")

                coords = capture_click_location()

                if coords:
                    x, y = coords['x'], coords['y']
                    action = Action(ActionType.MOUSE_CLICK, x=x, y=y)
                    macro.add_action(action)
                    print(f"\n✓ Added click at ({x}, {y})")
                else:
                    print("\n✗ Click capture cancelled")

            elif action_type == "type":
                text = input("Text to type: ")
                if text:
                    action = Action(ActionType.KEY_TYPE, text=text)
                    macro.add_action(action)
                    print(f"✓ Added type action: '{text}'")

            elif action_type == "wait":
                try:
                    duration = float(input("Wait duration (seconds): "))
                    action = Action(ActionType.WAIT, duration=duration)
                    macro.add_action(action)
                    print(f"✓ Added wait for {duration}s")
                except ValueError:
                    print("✗ Invalid duration - must be a number")

            else:
                print("✗ Unknown action type. Use: click, type, wait, or done")

        if len(macro.actions) == 0:
            print("\n⚠️  Warning: No actions added to macro")
        else:
            print(f"\n✓ Macro created with {len(macro.actions)} action(s)")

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

        # Let user select which profile to monitor
        print(f"\nFound {len(enabled_profiles)} profile(s)")
        print()
        print("Available profiles:")
        for i, profile in enumerate(enabled_profiles, 1):
            print(f"  {i}. {profile.name}")
        print()

        if len(enabled_profiles) == 1:
            selected_profile = enabled_profiles[0]
            print(f"Auto-selected: {selected_profile.name}")
        else:
            while True:
                choice = input(f"Select profile to monitor (1-{len(enabled_profiles)}): ").strip()
                try:
                    idx = int(choice) - 1
                    if 0 <= idx < len(enabled_profiles):
                        selected_profile = enabled_profiles[idx]
                        break
                except ValueError:
                    pass
                print("Invalid choice. Try again.")

        print(f"\nStarting monitoring for: {selected_profile.name}")
        enabled_profiles = [selected_profile]  # Monitor only the selected one

        # Ask about debug mode
        print("\n" + "="*60)
        print("Enable debug mode to see real-time similarity percentages?")
        print("This helps diagnose why triggers aren't firing.")
        print("="*60)
        debug_choice = input("Enable debug mode? (y/n, default=n): ").strip().lower()
        debug_mode = debug_choice == 'y'

        # Ask about visual snapshots
        print("\n" + "="*60)
        print("Save visual comparison snapshot?")
        print("Creates a live-updating image showing:")
        print("  • CURRENT - What program sees right now")
        print("  • TARGET - Your AFTER state")
        print("  • DIFFERENCE - Red highlights differences")
        print("Saved to: monitoring_snapshots/comparison_*.png")
        print("(Old snapshot deleted, only keeps latest)")
        print("="*60)
        snapshot_choice = input("Save snapshot? (y/n, default=n): ").strip().lower()
        save_snapshots = snapshot_choice == 'y'

        # Ask about threshold
        print("\n" + "="*60)
        print("Current trigger threshold: 95% similarity")
        print("If triggers aren't firing, you can lower this.")
        print("  • 95% = Very strict (default)")
        print("  • 85% = Moderate")
        print("  • 75% = Relaxed")
        print("="*60)
        threshold_input = input("Enter threshold (75-95, default=95): ").strip()
        try:
            threshold = float(threshold_input) / 100.0 if threshold_input else 0.95
            threshold = max(0.75, min(0.95, threshold))  # Clamp between 75-95%
        except ValueError:
            threshold = 0.95

        print(f"\n✓ Debug mode: {'ON' if debug_mode else 'OFF'}")
        print(f"✓ Save snapshots: {'ON' if save_snapshots else 'OFF'}")
        print(f"✓ Trigger threshold: {threshold*100:.0f}%")

        # Validate profile has captured states
        if not selected_profile.region:
            print("\n❌ ERROR: Profile has no region!")
            return

        if selected_profile.region.initial_image is None or selected_profile.region.target_image is None:
            print("\n❌ ERROR: Profile is missing captured states!")
            print("This usually happens when:")
            print("  • Profile was created but states weren't captured")
            print("  • Image files in previews/ folder were deleted")
            print()
            print("Solution: Create a new profile with option 1")
            return

        # Set up monitoring
        for profile in enabled_profiles:
            if profile.region:
                self.screen_monitor.add_region(profile.region)

        # Start monitoring in separate thread
        self.running = True
        self.monitoring_thread = threading.Thread(
            target=self._monitor_loop,
            args=(enabled_profiles, threshold, debug_mode, save_snapshots)
        )
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()

        print("\n" + "="*60)
        print("Monitoring active. Press Ctrl+C to stop.")
        print("="*60)
        if debug_mode:
            print("(Watching for similarity to reach threshold...)")
        if save_snapshots:
            print("(Live snapshot: monitoring_snapshots/comparison_*.png)")
            print("(Refreshes every 0.5 seconds - open in image viewer)")
        print()

        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\nStopping monitoring...")
            self.running = False
            if self.monitoring_thread:
                self.monitoring_thread.join()

    def _monitor_loop(self, profiles, threshold=0.95, debug=False, save_snapshots=False):
        """Main monitoring loop"""
        print(f"🔍 Monitor loop started for {len(profiles)} profile(s)")
        print(f"   Debug: {debug}, Snapshots: {save_snapshots}, Threshold: {threshold*100:.0f}%")
        print()

        iteration = 0
        while self.running:
            iteration += 1
            for profile in profiles:
                if not profile.region or not profile.macro:
                    if iteration == 1:
                        print(f"⚠️  Skipping profile '{profile.name}' - missing region or macro")
                    continue

                # Verbose logging on first iteration
                if iteration == 1:
                    print(f"✓ Monitoring profile: {profile.name}")
                    print(f"  Region: {profile.region.width}x{profile.region.height} at ({profile.region.x}, {profile.region.y})")
                    if profile.region.is_window_relative:
                        print(f"  🪟 Window tracking: {profile.region.window_app}")
                        print(f"     Relative offset: ({profile.region.relative_x}, {profile.region.relative_y})")
                    print()
                    print("Starting monitoring checks (every 0.5 seconds)...")
                    print("-" * 60)

                # ALWAYS capture current state and compare
                current = profile.region.capture()

                # Check if capture failed (e.g., window off-screen)
                if current is None:
                    # Skip this iteration - window might be off-screen
                    time.sleep(0.5)
                    continue

                similarity = profile.region.compare_images(current, profile.region.target_image)

                # ALWAYS show comparison result (not just in debug mode)
                timestamp = time.strftime('%H:%M:%S')
                status = "✓ MATCH!" if similarity >= threshold else "  checking"
                print(f"[{timestamp}] Similarity: {similarity*100:5.1f}% (need {threshold*100:.0f}%) {status}", flush=True)

                # Save snapshots if requested (use the SAME current image we just captured)
                if save_snapshots:
                    import os
                    import glob
                    os.makedirs("monitoring_snapshots", exist_ok=True)

                    # Delete old images
                    for old_file in glob.glob("monitoring_snapshots/current_*.png") + glob.glob("monitoring_snapshots/comparison_*.png"):
                        try:
                            os.remove(old_file)
                        except:
                            pass

                    # Save current image
                    from PIL import Image
                    ts = time.strftime('%Y%m%d_%H%M%S')
                    current_path = f"monitoring_snapshots/current_{ts}.png"
                    Image.fromarray(current).save(current_path)

                    # Save comparison image
                    comparison_path = f"monitoring_snapshots/comparison_{ts}.png"
                    profile.region._create_comparison_image(current, profile.region.target_image, similarity, comparison_path)

                # Check if target state is detected
                if similarity >= threshold:
                    print()
                    print("=" * 60)
                    print(f"🎯 TRIGGER DETECTED: {profile.name}")
                    print("=" * 60)
                    print(f"  Time: {timestamp}")
                    print(f"  Similarity: {similarity*100:.1f}%")
                    print(f"  Threshold: {threshold*100:.0f}%")
                    print()

                    # Execute the macro
                    try:
                        profile.macro.execute()
                    except Exception as e:
                        print(f"❌ Error executing macro: {e}")

                    # Reset to avoid repeated triggers
                    print()
                    print("⏸  Cooldown: 2 seconds to avoid re-triggering...")
                    time.sleep(2)
                    print("👀 Monitoring resumed...")
                    print("-" * 60)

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
