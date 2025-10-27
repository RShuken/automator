#!/usr/bin/env python3
"""
Monitoring Demo - Self-contained test to see automation in action

This creates a simple test window with a button that changes color.
You'll capture BEFORE (red) and AFTER (green) states, then watch
the automation trigger when you click the button to change colors.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QLabel, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
import time
import threading

from src.screen_monitor import ScreenRegion
from src.automation_macro import AutomationMacro, Action, ActionType


class DemoWindow(QMainWindow):
    """Simple window that changes state for testing"""

    def __init__(self):
        super().__init__()
        self.state = "BEFORE"  # Start in BEFORE state
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Monitoring Demo Window")
        self.setGeometry(100, 100, 400, 300)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()
        central.setLayout(layout)

        # Title
        title = QLabel("Monitoring Demo")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # State label
        self.state_label = QLabel("STATE: BEFORE")
        self.state_label.setFont(QFont("Arial", 48, QFont.Bold))
        self.state_label.setAlignment(Qt.AlignCenter)
        self.state_label.setStyleSheet("background-color: #ff4444; color: white; padding: 40px;")
        layout.addWidget(self.state_label)

        # Toggle button
        self.toggle_btn = QPushButton("Click to Change State")
        self.toggle_btn.setFont(QFont("Arial", 16))
        self.toggle_btn.setMinimumHeight(60)
        self.toggle_btn.clicked.connect(self.toggle_state)
        layout.addWidget(self.toggle_btn)

        # Instructions
        instructions = QLabel("Click the button to toggle between BEFORE and AFTER states")
        instructions.setAlignment(Qt.AlignCenter)
        layout.addWidget(instructions)

    def toggle_state(self):
        """Toggle between BEFORE and AFTER states"""
        if self.state == "BEFORE":
            self.state = "AFTER"
            self.state_label.setText("STATE: AFTER")
            self.state_label.setStyleSheet("background-color: #44ff44; color: black; padding: 40px;")
        else:
            self.state = "BEFORE"
            self.state_label.setText("STATE: BEFORE")
            self.state_label.setStyleSheet("background-color: #ff4444; color: white; padding: 40px;")

    def set_state(self, state):
        """Programmatically set the state"""
        if state == "AFTER" and self.state == "BEFORE":
            self.toggle_state()
        elif state == "BEFORE" and self.state == "AFTER":
            self.toggle_state()


def run_demo():
    """Run the complete demo"""
    print("="*70)
    print("               MONITORING DEMO - STEP BY STEP")
    print("="*70)
    print()
    print("This demo will:")
    print("  1. Show you a test window with BEFORE/AFTER states")
    print("  2. Walk you through capturing both states")
    print("  3. Create a test automation")
    print("  4. Start monitoring and show it working!")
    print()
    input("Press Enter to start...")

    # Create Qt application
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    # Create demo window
    print("\n" + "="*70)
    print("STEP 1: Creating demo window...")
    print("="*70)
    demo_window = DemoWindow()
    demo_window.show()
    demo_window.raise_()
    demo_window.activateWindow()

    print("✓ Demo window opened!")
    print("  You should see a window with a RED box saying 'STATE: BEFORE'")
    print()

    # Let user position window
    input("Position the window where you want it, then press Enter...")

    # Get window geometry for region
    geometry = demo_window.geometry()
    state_label_geometry = demo_window.state_label.geometry()

    # Calculate absolute position of the state label
    window_x = geometry.x()
    window_y = geometry.y()
    label_x = state_label_geometry.x()
    label_y = state_label_geometry.y()
    label_width = state_label_geometry.width()
    label_height = state_label_geometry.height()

    # Account for window frame
    abs_x = window_x + label_x + 10
    abs_y = window_y + label_y + 40  # Account for title bar

    print("\n" + "="*70)
    print("STEP 2: Creating monitoring region...")
    print("="*70)
    print(f"  Region: {label_width}x{label_height} at ({abs_x}, {abs_y})")

    # Create region
    region = ScreenRegion(
        x=abs_x,
        y=abs_y,
        width=label_width,
        height=label_height,
        name="Demo Region"
    )

    # Capture BEFORE state
    print("\n" + "="*70)
    print("STEP 3: Capturing BEFORE state...")
    print("="*70)
    print("  The window should show RED 'STATE: BEFORE'")
    time.sleep(1)

    demo_window.set_state("BEFORE")
    app.processEvents()
    time.sleep(0.5)

    region.set_initial_state()
    print("✓ BEFORE state captured!")

    # Capture AFTER state
    print("\n" + "="*70)
    print("STEP 4: Capturing AFTER state...")
    print("="*70)
    print("  Changing window to show GREEN 'STATE: AFTER'")
    time.sleep(1)

    demo_window.set_state("AFTER")
    app.processEvents()
    time.sleep(0.5)

    region.set_target_state()
    print("✓ AFTER state captured!")

    # Create a simple macro
    print("\n" + "="*70)
    print("STEP 5: Creating automation macro...")
    print("="*70)
    macro = AutomationMacro("Demo Macro")
    # Just print a message when triggered
    print("  Macro will print: '🎯 AUTOMATION TRIGGERED!' when state changes")

    # Reset to BEFORE state
    print("\n" + "="*70)
    print("STEP 6: Resetting to BEFORE state...")
    print("="*70)
    demo_window.set_state("BEFORE")
    app.processEvents()
    time.sleep(0.5)
    print("✓ Window reset to BEFORE state (RED)")

    # Start monitoring
    print("\n" + "="*70)
    print("STEP 7: Starting monitoring...")
    print("="*70)
    print()
    print("Monitoring will check every 0.5 seconds")
    print("When you click the button to change to AFTER state (GREEN),")
    print("you'll see the automation trigger!")
    print()
    print("Debug mode: ON (showing similarity %)")
    print("Snapshot mode: ON (saving to monitoring_snapshots/)")
    print("Threshold: 85%")
    print()
    input("Press Enter to start monitoring...")

    running = True
    triggered_count = 0

    def monitor_loop():
        nonlocal running, triggered_count
        iteration = 0

        while running:
            iteration += 1

            # Check for change
            similarity = region.compare_images(region.capture(), region.target_image)

            # Show debug output
            print(f"\r[Demo Region] Similarity to TARGET: {similarity*100:.1f}% (need 85%)", end='', flush=True)

            # Save snapshot
            if iteration % 2 == 0:  # Every second
                region.check_for_change(threshold=0.85, debug=False, save_snapshots=True)

            # Check if triggered
            if similarity >= 0.85:
                print()  # New line
                print()
                print("🎯 " + "="*66)
                print("🎯  AUTOMATION TRIGGERED!")
                print("🎯 " + "="*66)
                print()
                print(f"  Similarity: {similarity*100:.1f}%")
                print(f"  State change detected: BEFORE → AFTER")
                print(f"  Trigger count: {triggered_count + 1}")
                print()
                print("  ✓ In a real automation, your actions would execute here!")
                print("    (clicks, typing, etc.)")
                print()
                print("="*70)
                print()

                triggered_count += 1

                # Wait a bit to avoid repeated triggers
                time.sleep(2)
                print("\n👀 Monitoring resumed...\n")

            time.sleep(0.5)

    # Start monitoring thread
    monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
    monitor_thread.start()

    print()
    print("="*70)
    print("MONITORING ACTIVE!")
    print("="*70)
    print()
    print("Now click the 'Click to Change State' button in the demo window")
    print("to toggle to AFTER state (GREEN) and watch the automation trigger!")
    print()
    print("Snapshot saved to: monitoring_snapshots/comparison_*.png")
    print("You can open this image to see the visual comparison!")
    print()
    print("Press Ctrl+C to stop monitoring")
    print("="*70)
    print()

    try:
        while True:
            app.processEvents()
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n\n" + "="*70)
        print("DEMO STOPPED")
        print("="*70)
        print(f"\nTotal triggers detected: {triggered_count}")
        print("\nDemo complete! You've seen the monitoring system in action.")
        print()
        running = False
        monitor_thread.join(timeout=1)
        demo_window.close()


if __name__ == "__main__":
    run_demo()
