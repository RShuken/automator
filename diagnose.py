#!/usr/bin/env python3
"""
Diagnostic Tool - Find out why monitoring isn't working

This will check:
1. Are states actually being captured?
2. What's the similarity between BEFORE and AFTER?
3. Is monitoring loop running?
4. What does the program actually see?
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from src.profile_manager import ProfileManager
from PIL import Image
import numpy as np


def diagnose():
    print("="*70)
    print("          DIAGNOSTIC TOOL - Troubleshooting Monitoring")
    print("="*70)
    print()

    # Load profile manager
    pm = ProfileManager()
    pm.load_all_profiles()

    profiles = pm.list_profiles()

    if not profiles:
        print("❌ ERROR: No profiles found!")
        print()
        print("You need to create a profile first:")
        print("  ./run.sh")
        print("  Choose option 1 (Create new automation profile)")
        print()
        return

    print(f"✓ Found {len(profiles)} profile(s)")
    print()

    # List profiles
    print("Available profiles:")
    for i, pfile in enumerate(profiles, 1):
        print(f"  {i}. {pfile}")
    print()

    if len(profiles) == 1:
        choice = 1
        print(f"Auto-selecting profile: {profiles[0]}")
    else:
        choice = int(input(f"Select profile to diagnose (1-{len(profiles)}): ").strip())

    profile_file = profiles[choice - 1]
    profile = pm.load_profile(profile_file.replace('.json', ''))

    print()
    print("="*70)
    print(f"DIAGNOSING: {profile.name}")
    print("="*70)
    print()

    # Check 1: Does profile have a region?
    print("CHECK 1: Profile Configuration")
    print("-" * 70)

    if not profile.region:
        print("❌ ERROR: Profile has no region!")
        print("   The region wasn't set during profile creation.")
        print()
        return

    print(f"✓ Region exists: {profile.region.width}x{profile.region.height} at ({profile.region.x}, {profile.region.y})")

    if not profile.macro:
        print("⚠️  WARNING: Profile has no macro (no actions)")
    else:
        print(f"✓ Macro exists: {len(profile.macro.actions)} action(s)")

    print()

    # Check 2: Were BEFORE/AFTER states captured?
    print("CHECK 2: State Capture")
    print("-" * 70)

    if profile.region.initial_image is None:
        print("❌ ERROR: BEFORE state was never captured!")
        print("   The initial_image is None")
        print()
        return

    print(f"✓ BEFORE state captured: {profile.region.initial_image.shape}")

    if profile.region.target_image is None:
        print("❌ ERROR: AFTER state was never captured!")
        print("   The target_image is None")
        print()
        return

    print(f"✓ AFTER state captured: {profile.region.target_image.shape}")
    print()

    # Check 3: What's the difference between states?
    print("CHECK 3: State Comparison")
    print("-" * 70)

    similarity = profile.region.compare_images(
        profile.region.initial_image,
        profile.region.target_image
    )

    print(f"Similarity between BEFORE and AFTER: {similarity*100:.1f}%")
    print()

    if similarity > 0.95:
        print("❌ PROBLEM FOUND: States are TOO SIMILAR (>95%)")
        print()
        print("This means:")
        print("  • BEFORE and AFTER look almost identical")
        print("  • There's not enough visual difference to detect")
        print("  • The trigger will never fire with 95% threshold")
        print()
        print("Solutions:")
        print("  1. Recapture with MORE obvious difference")
        print("  2. Lower threshold to 85% or 75%")
        print("  3. Select a different region that changes more")
        print()
    elif similarity > 0.85:
        print("⚠️  WARNING: States are somewhat similar (85-95%)")
        print()
        print("This might work but could be unreliable.")
        print("Try lowering threshold to 75-80%")
        print()
    else:
        print(f"✓ GOOD: States are {100-similarity*100:.1f}% different")
        print("   This should be detected reliably!")
        print()

    # Check 4: Save comparison images for visual inspection
    print("CHECK 4: Visual Inspection")
    print("-" * 70)

    os.makedirs("diagnosis", exist_ok=True)

    # Save BEFORE state
    before_path = "diagnosis/before_state.png"
    Image.fromarray(profile.region.initial_image).save(before_path)
    print(f"✓ Saved BEFORE state to: {before_path}")

    # Save AFTER state
    after_path = "diagnosis/after_state.png"
    Image.fromarray(profile.region.target_image).save(after_path)
    print(f"✓ Saved AFTER state to: {after_path}")

    # Create side-by-side comparison
    comparison_path = "diagnosis/comparison.png"
    profile.region._create_comparison_image(
        profile.region.initial_image,
        profile.region.target_image,
        similarity,
        comparison_path
    )
    print(f"✓ Saved comparison to: {comparison_path}")
    print()

    print("Open these images to see what was captured:")
    print(f"  open {before_path}")
    print(f"  open {after_path}")
    print(f"  open {comparison_path}")
    print()

    # Check 5: Test live capture
    print("CHECK 5: Live Capture Test")
    print("-" * 70)
    print()
    print("Now let's see what the program sees RIGHT NOW...")
    input("Arrange your screen, then press Enter to capture current state...")

    current = profile.region.capture()
    current_path = "diagnosis/current_state.png"
    Image.fromarray(current).save(current_path)
    print(f"✓ Saved CURRENT state to: {current_path}")

    # Compare current to target
    current_similarity = profile.region.compare_images(current, profile.region.target_image)
    print()
    print(f"Similarity of CURRENT to AFTER: {current_similarity*100:.1f}%")

    if current_similarity >= 0.85:
        print("✓ CURRENT matches AFTER - would trigger at 85% threshold!")
    elif current_similarity >= 0.75:
        print("⚠️  CURRENT somewhat matches AFTER - would trigger at 75% threshold")
    else:
        print(f"❌ CURRENT does NOT match AFTER (only {current_similarity*100:.1f}% similar)")
        print("   This is why monitoring isn't triggering!")

    print()

    # Summary
    print("="*70)
    print("DIAGNOSIS COMPLETE")
    print("="*70)
    print()

    print("Key Findings:")
    print(f"  • BEFORE vs AFTER similarity: {similarity*100:.1f}%")
    print(f"  • CURRENT vs AFTER similarity: {current_similarity*100:.1f}%")
    print()

    if similarity > 0.95:
        print("🔴 MAIN ISSUE: BEFORE and AFTER are too similar!")
        print("   Action: Recapture with bigger visual difference")
    elif current_similarity < 0.75:
        print("🔴 MAIN ISSUE: Current screen doesn't match AFTER state!")
        print("   Action: Make sure your screen shows the AFTER state,")
        print("           or the region is capturing the right area")
    else:
        print("🟢 Everything looks good!")
        print("   If monitoring still doesn't work, try:")
        print("   • Lowering threshold to 75-80%")
        print("   • Checking if monitoring loop is actually running")

    print()
    print("All diagnostic images saved to diagnosis/ directory")
    print()


if __name__ == "__main__":
    diagnose()
