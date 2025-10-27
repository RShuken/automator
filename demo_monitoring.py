#!/usr/bin/env python3
"""
Monitoring Demo - Self-contained test to see automation in action

This creates a test window with interactive elements and demonstrates
the automation actually performing actions when state changes.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton, QLabel,
                             QVBoxLayout, QWidget, QLineEdit, QHBoxLayout)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
import time
import threading
import pyautogui

from src.screen_monitor import ScreenRegion
from src.automation_macro import AutomationMacro, Action, ActionType


class DemoWindow(QMainWindow):
    """Demo window with interactive elements for automation testing"""

    def __init__(self):
        super().__init__()
        self.state = "BEFORE"
        self.click_count = 0
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Automation Demo Window")
        self.setGeometry(100, 100, 600, 500)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()
        central.setLayout(layout)

        # Title
        title = QLabel("Automation Demo")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # State indicator (trigger area)
        self.state_label = QLabel("STATE: BEFORE")
        self.state_label.setFont(QFont("Arial", 48, QFont.Bold))
        self.state_label.setAlignment(Qt.AlignCenter)
        self.state_label.setStyleSheet("background-color: #ff4444; color: white; padding: 40px;")
        layout.addWidget(self.state_label)

        # Toggle button
        self.toggle_btn = QPushButton("Click to Trigger Automation")
        self.toggle_btn.setFont(QFont("Arial", 16, QFont.Bold))
        self.toggle_btn.setMinimumHeight(60)
        self.toggle_btn.setStyleSheet("background-color: #4444ff; color: white;")
        self.toggle_btn.clicked.connect(self.toggle_state)
        layout.addWidget(self.toggle_btn)

        # Separator
        separator = QLabel("─" * 60)
        separator.setAlignment(Qt.AlignCenter)
        layout.addWidget(separator)

        # Interactive Elements Section
        elements_label = QLabel("Interactive Elements (Automation Targets)")
        elements_label.setFont(QFont("Arial", 14, QFont.Bold))
        elements_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(elements_label)

        # 1. Action Button
        button_layout = QHBoxLayout()
        button_label = QLabel("Button:")
        button_label.setMinimumWidth(100)
        button_layout.addWidget(button_label)

        self.action_button = QPushButton("Click Me!")
        self.action_button.setMinimumHeight(40)
        self.action_button.setStyleSheet("background-color: #44aa44; color: white; font-size: 14pt;")
        self.action_button.clicked.connect(self.on_action_button_click)
        button_layout.addWidget(self.action_button)

        self.click_counter = QLabel("Clicks: 0")
        self.click_counter.setFont(QFont("Arial", 12))
        self.click_counter.setMinimumWidth(100)
        button_layout.addWidget(self.click_counter)
        layout.addLayout(button_layout)

        # 2. Text Input
        text_layout = QHBoxLayout()
        text_label = QLabel("Text Field:")
        text_label.setMinimumWidth(100)
        text_layout.addWidget(text_label)

        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Automation will type here...")
        self.text_input.setMinimumHeight(40)
        self.text_input.setFont(QFont("Arial", 12))
        text_layout.addWidget(self.text_input)
        layout.addLayout(text_layout)

        # 3. Counter
        counter_layout = QHBoxLayout()
        counter_label = QLabel("Counter:")
        counter_label.setMinimumWidth(100)
        counter_layout.addWidget(counter_label)

        self.counter_display = QLabel("0")
        self.counter_display.setFont(QFont("Arial", 32, QFont.Bold))
        self.counter_display.setAlignment(Qt.AlignCenter)
        self.counter_display.setStyleSheet("background-color: #f0f0f0; padding: 10px;")
        self.counter_display.setMinimumHeight(60)
        counter_layout.addWidget(self.counter_display)

        self.counter_value = 0
        layout.addLayout(counter_layout)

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

    def on_action_button_click(self):
        """Handle manual button clicks"""
        self.click_count += 1
        self.click_counter.setText(f"Clicks: {self.click_count}")
        self.action_button.setText(f"Clicked {self.click_count}x!")
        QTimer.singleShot(500, lambda: self.action_button.setText("Click Me!"))

    def perform_button_click(self):
        """Programmatically click the button (automation)"""
        self.on_action_button_click()

    def perform_text_type(self, text):
        """Programmatically type text (automation)"""
        self.text_input.setFocus()
        current = self.text_input.text()
        self.text_input.setText(current + text)

    def perform_counter_increment(self):
        """Programmatically increment counter (automation)"""
        self.counter_value += 1
        self.counter_display.setText(str(self.counter_value))


def run_demo():
    """Run the complete demo"""
    print("="*70)
    print("          INTERACTIVE AUTOMATION DEMO")
    print("="*70)
    print()
    print("This demo will:")
    print("  1. Show you a window with interactive elements")
    print("  2. Let you choose which action to automate")
    print("  3. Capture BEFORE/AFTER states automatically")
    print("  4. Start monitoring and PERFORM the automation!")
    print()
    input("Press Enter to start...")

    # Create Qt application
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    # Create demo window
    print("\n" + "="*70)
    print("STEP 1: Creating demo window with interactive elements...")
    print("="*70)
    demo_window = DemoWindow()
    demo_window.show()
    demo_window.raise_()
    demo_window.activateWindow()

    print("✓ Demo window opened!")
    print()
    print("You should see:")
    print("  • RED box (trigger area)")
    print("  • Button that can be clicked")
    print("  • Text field for typing")
    print("  • Counter that can increment")
    print()
    input("Position the window where you want it, then press Enter...")

    # Let user choose action
    print("\n" + "="*70)
    print("STEP 2: Choose what action to automate...")
    print("="*70)
    print()
    print("When the state changes from RED→GREEN, the automation will:")
    print()
    print("Available actions:")
    print("  1. Click the 'Click Me!' button")
    print("  2. Type 'Hello from automation!' in the text field")
    print("  3. Increment the counter by 1")
    print()

    while True:
        choice = input("Enter your choice (1-3): ").strip()
        if choice in ['1', '2', '3']:
            break
        print("Invalid choice. Please enter 1, 2, or 3")

    action_choice = int(choice)
    action_descriptions = {
        1: "Click the 'Click Me!' button",
        2: "Type 'Hello from automation!' in text field",
        3: "Increment the counter"
    }

    print(f"\n✓ You chose: {action_descriptions[action_choice]}")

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
    abs_y = window_y + label_y + 40

    print("\n" + "="*70)
    print("STEP 3: Setting up monitoring region...")
    print("="*70)
    print(f"  Watching: {label_width}x{label_height} at ({abs_x}, {abs_y})")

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
    print("STEP 4: Capturing BEFORE state (RED)...")
    print("="*70)
    time.sleep(1)

    demo_window.set_state("BEFORE")
    app.processEvents()
    time.sleep(0.5)

    region.set_initial_state()
    print("✓ BEFORE state captured!")

    # Capture AFTER state
    print("\n" + "="*70)
    print("STEP 5: Capturing AFTER state (GREEN)...")
    print("="*70)
    print("  Changing to GREEN...")
    time.sleep(1)

    demo_window.set_state("AFTER")
    app.processEvents()
    time.sleep(0.5)

    region.set_target_state()
    print("✓ AFTER state captured!")

    # Reset to BEFORE state
    print("\n" + "="*70)
    print("STEP 6: Resetting to BEFORE state...")
    print("="*70)
    demo_window.set_state("BEFORE")
    app.processEvents()
    time.sleep(0.5)
    print("✓ Window reset to BEFORE (RED)")

    # Start monitoring
    print("\n" + "="*70)
    print("STEP 7: Starting monitoring with REAL automation...")
    print("="*70)
    print()
    print(f"Action configured: {action_descriptions[action_choice]}")
    print()
    print("When you click 'Click to Trigger Automation' button:")
    print("  1. State changes RED → GREEN")
    print("  2. Monitoring detects the change")
    print(f"  3. Automation performs: {action_descriptions[action_choice]}")
    print()
    input("Press Enter to start monitoring...")

    running = True
    triggered_count = 0

    def perform_automation_action():
        """Execute the chosen automation action"""
        if action_choice == 1:
            # Click the button
            demo_window.perform_button_click()
        elif action_choice == 2:
            # Type text
            demo_window.perform_text_type("Hello from automation! ")
        elif action_choice == 3:
            # Increment counter
            demo_window.perform_counter_increment()

    def monitor_loop():
        nonlocal running, triggered_count
        iteration = 0

        while running:
            iteration += 1

            # Check for change
            similarity = region.compare_images(region.capture(), region.target_image)

            # Show debug output
            print(f"\r[Demo Region] Similarity to TARGET: {similarity*100:.1f}% (need 85%)", end='', flush=True)

            # Save snapshot occasionally
            if iteration % 2 == 0:
                region.check_for_change(threshold=0.85, debug=False, save_snapshots=True)

            # Check if triggered
            if similarity >= 0.85:
                print()
                print()
                print("🎯 " + "="*66)
                print("🎯  AUTOMATION TRIGGERED - PERFORMING ACTION!")
                print("🎯 " + "="*66)
                print()
                print(f"  Similarity: {similarity*100:.1f}%")
                print(f"  Action: {action_descriptions[action_choice]}")
                print()

                # PERFORM THE ACTUAL AUTOMATION
                perform_automation_action()

                print(f"  ✓ Action completed! (Trigger #{triggered_count + 1})")
                print()
                print("="*70)
                print()

                triggered_count += 1
                time.sleep(2)
                print("\n👀 Monitoring resumed...\n")

            app.processEvents()  # Keep GUI responsive
            time.sleep(0.5)

    # Start monitoring thread
    monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
    monitor_thread.start()

    print()
    print("="*70)
    print("🚀 MONITORING ACTIVE - AUTOMATION READY!")
    print("="*70)
    print()
    print("Now watch closely:")
    print("  1. Click the 'Click to Trigger Automation' button (turns GREEN)")
    print(f"  2. Watch the automation perform: {action_descriptions[action_choice]}")
    print("  3. Click again to toggle back to RED, then GREEN again")
    print("  4. Each time you go to GREEN, automation fires!")
    print()
    print("Visual snapshot: monitoring_snapshots/comparison_*.png")
    print("Press Ctrl+C to stop")
    print("="*70)
    print()

    try:
        while True:
            app.processEvents()
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n\n" + "="*70)
        print("DEMO COMPLETE!")
        print("="*70)
        print(f"\nTotal automations triggered: {triggered_count}")
        print(f"Action performed: {action_descriptions[action_choice]}")
        print("\nYou've seen the automation system working end-to-end!")
        print()
        running = False
        monitor_thread.join(timeout=1)
        demo_window.close()


if __name__ == "__main__":
    run_demo()
