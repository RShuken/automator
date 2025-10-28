#!/usr/bin/env python3
"""
Quick test to verify window tracking works
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from src.window_tracker import WindowTracker

def test_window_detection():
    """Test that window detection works"""
    print("=" * 70)
    print("Window Tracking Test")
    print("=" * 70)
    print()

    tracker = WindowTracker()

    # Get all windows
    print("1. Testing window detection...")
    windows = tracker.get_all_windows()

    if not windows:
        print("❌ No windows found!")
        print("   This is unusual - there should be at least some visible windows.")
        return False

    print(f"✓ Found {len(windows)} window(s)")
    print()

    # Show first 10 windows
    print("2. Sample windows detected:")
    print("-" * 70)
    for i, window in enumerate(windows[:10], 1):
        print(f"{i}. {window.app_name}")
        if window.window_title:
            print(f"   Title: {window.window_title}")
        print(f"   Position: ({window.x}, {window.y}), Size: {window.width}x{window.height}")
        print()

    if len(windows) > 10:
        print(f"... and {len(windows) - 10} more windows")
        print()

    # Test finding window at a specific point
    print("3. Testing point-based window detection...")
    print("   Checking center of screen...")

    # Assume screen is 1920x1080 (typical), check center
    center_x, center_y = 960, 540
    window_at_center = tracker.find_window_at_point(center_x, center_y)

    if window_at_center:
        print(f"✓ Found window at ({center_x}, {center_y}):")
        print(f"  App: {window_at_center.app_name}")
        if window_at_center.window_title:
            print(f"  Title: {window_at_center.window_title}")
    else:
        print(f"  No window found at center (this is okay if screen is empty)")

    print()
    print("=" * 70)
    print("✓ Window tracking system is functional!")
    print("=" * 70)
    print()
    print("Next steps:")
    print("1. Run: ./run.sh")
    print("2. Create new profile (option 1)")
    print("3. Select region inside a window")
    print("4. Say YES to window tracking")
    print("5. Move the window and test monitoring!")
    print()

    return True


if __name__ == "__main__":
    try:
        success = test_window_detection()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
