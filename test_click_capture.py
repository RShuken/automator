#!/usr/bin/env python3
"""
Test script for click coordinate capture
"""
import sys
sys.path.insert(0, '/Users/shuken/AI/coding/automator')

from src.region_selector import capture_click_location

print("=" * 60)
print("TESTING CLICK COORDINATE CAPTURE")
print("=" * 60)
print()
print("This will test the visual click capture overlay.")
print("When the overlay appears, click anywhere on the screen.")
print()
input("Press Enter to start the test...")

coords = capture_click_location()

print()
print("=" * 60)
if coords:
    print(f"✓ SUCCESS: Captured click at ({coords['x']}, {coords['y']})")
else:
    print("✗ CANCELLED: No coordinates captured")
print("=" * 60)
