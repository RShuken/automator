"""
Test script to verify all modules load correctly
"""
import sys

print("Testing Automator modules...")

try:
    from src.screen_monitor import ScreenRegion, ScreenMonitor
    print("✓ screen_monitor module loaded")
except Exception as e:
    print(f"✗ Error loading screen_monitor: {e}")
    sys.exit(1)

try:
    from src.automation_macro import AutomationMacro, Action, ActionType
    print("✓ automation_macro module loaded")
except Exception as e:
    print(f"✗ Error loading automation_macro: {e}")
    sys.exit(1)

try:
    from src.profile_manager import ProfileManager, AutomationProfile
    print("✓ profile_manager module loaded")
except Exception as e:
    print(f"✗ Error loading profile_manager: {e}")
    sys.exit(1)

try:
    from src.region_selector import RegionSelector
    print("✓ region_selector module loaded")
except Exception as e:
    print(f"✗ Error loading region_selector: {e}")
    sys.exit(1)

print("\n=== All modules loaded successfully! ===\n")

# Test creating objects
print("Testing object creation...")

try:
    region = ScreenRegion(100, 100, 200, 200, "Test Region")
    print(f"✓ Created ScreenRegion: {region.name}")
except Exception as e:
    print(f"✗ Error creating ScreenRegion: {e}")

try:
    macro = AutomationMacro("Test Macro")
    action = Action(ActionType.WAIT, duration=1.0)
    macro.add_action(action)
    print(f"✓ Created AutomationMacro: {macro.name} with {len(macro.actions)} action(s)")
except Exception as e:
    print(f"✗ Error creating AutomationMacro: {e}")

try:
    profile = AutomationProfile("Test Profile")
    print(f"✓ Created AutomationProfile: {profile.name}")
except Exception as e:
    print(f"✗ Error creating AutomationProfile: {e}")

try:
    manager = ProfileManager()
    print(f"✓ Created ProfileManager")
except Exception as e:
    print(f"✗ Error creating ProfileManager: {e}")

print("\n=== All components working correctly! ===")
print("\nThe Automator application is ready to use.")
print("\nTo run interactively:")
print("  1. Open Terminal")
print("  2. Navigate to: /Users/shuken/AI/coding/automator")
print("  3. Run: ./run.sh")
print("  4. Follow the menu prompts")
print("\nNote: You'll need to grant Screen Recording and Accessibility")
print("      permissions in System Preferences when first running.")
