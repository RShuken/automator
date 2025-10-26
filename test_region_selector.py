#!/usr/bin/env python3
"""
Test script for region selector
Run this to test if the region selector overlay appears
"""
import sys
sys.path.insert(0, '/Users/shuken/AI/coding/automator')

from src.region_selector import select_region

print("=== Region Selector Test ===")
print("This will test if the overlay window appears correctly.")
print("Starting in 2 seconds...")

import time
time.sleep(2)

result = select_region()

if result:
    print(f"\nSuccess! Selected region: {result}")
else:
    print("\nSelection was cancelled or failed")
