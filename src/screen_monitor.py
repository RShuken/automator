"""
Screen Monitor Module
Handles screen capture and region monitoring for change detection
"""
import time
import numpy as np
from PIL import Image, ImageGrab
import cv2


class ScreenRegion:
    """Represents a region of the screen to monitor"""

    def __init__(self, x, y, width, height, name="Region",
                 window_app=None, window_title=None, window_id=None,
                 relative_x=None, relative_y=None,
                 relative_x_percent=None, relative_y_percent=None,
                 relative_width_percent=None, relative_height_percent=None,
                 original_window_width=None, original_window_height=None):
        # Absolute screen coordinates (for backward compatibility)
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.name = name
        self.initial_image = None
        self.target_image = None

        # Window tracking (optional)
        self.window_app = window_app  # App name (e.g., "Safari")
        self.window_title = window_title  # Window title
        self.window_id = window_id  # Window ID for faster lookup

        # Position tracking (pixels and percentages)
        self.relative_x = relative_x  # X offset from window's top-left (pixels)
        self.relative_y = relative_y  # Y offset from window's top-left (pixels)
        self.relative_x_percent = relative_x_percent  # X as percentage of window width
        self.relative_y_percent = relative_y_percent  # Y as percentage of window height

        # Size tracking (percentages for scaling)
        self.relative_width_percent = relative_width_percent  # Region width as % of window width
        self.relative_height_percent = relative_height_percent  # Region height as % of window height

        # Original window dimensions (to detect resizing)
        self.original_window_width = original_window_width
        self.original_window_height = original_window_height

        # Track if this region uses window tracking
        self.is_window_relative = (window_app is not None)

    def capture(self):
        """Capture the current state of this region"""
        # If window tracking is enabled, update position first
        if self.is_window_relative:
            self._update_position_from_window()

        bbox = (self.x, self.y, self.x + self.width, self.y + self.height)

        try:
            screenshot = ImageGrab.grab(bbox=bbox)
            return np.array(screenshot)
        except (OSError, ValueError, Exception) as e:
            # Region is off-screen or invalid
            # This can happen when window is dragged outside display bounds
            if "does not intersect any displays" in str(e) or "cannot identify image" in str(e):
                # Silently skip - this is expected when window is off-screen
                return None
            else:
                # Unexpected error - show warning
                print(f"\n⚠️  Warning: Could not capture region: {e}")
                return None

    def _update_position_from_window(self):
        """Update absolute coordinates and size based on current window position and scale"""
        from .window_tracker import WindowTracker

        tracker = WindowTracker()
        window_pos = tracker.get_window_position(
            self.window_app,
            self.window_title,
            fallback_id=self.window_id
        )

        if window_pos:
            window_x, window_y, window_width, window_height = window_pos

            # Check if window has been resized
            window_resized = (
                self.original_window_width and self.original_window_height and
                (window_width != self.original_window_width or
                 window_height != self.original_window_height)
            )

            if window_resized and self.relative_x_percent is not None:
                # Window resized - use percentage-based scaling
                # This handles moving between monitors with different resolutions
                old_width, old_height = self.width, self.height
                self.x = window_x + int(window_width * self.relative_x_percent)
                self.y = window_y + int(window_height * self.relative_y_percent)
                self.width = int(window_width * self.relative_width_percent)
                self.height = int(window_height * self.relative_height_percent)

                # Log the scaling (only print once per resize)
                if not hasattr(self, '_last_scaled_size') or self._last_scaled_size != (window_width, window_height):
                    print(f"\n📐 Window resized! Scaling region proportionally:")
                    print(f"   Window: {self.original_window_width}x{self.original_window_height} → {window_width}x{window_height}")
                    print(f"   Region: {old_width}x{old_height} → {self.width}x{self.height}")

                    # CRITICAL: Resize the stored target and initial images to match new size
                    if self.target_image is not None:
                        from PIL import Image as PILImage
                        import cv2
                        # Resize target image to new region dimensions
                        self.target_image = cv2.resize(self.target_image, (self.width, self.height))
                        print(f"   Resized target image to match new region size")

                    if self.initial_image is not None:
                        from PIL import Image as PILImage
                        import cv2
                        # Resize initial image to new region dimensions
                        self.initial_image = cv2.resize(self.initial_image, (self.width, self.height))
                        print(f"   Resized initial image to match new region size")

                    self._last_scaled_size = (window_width, window_height)
            else:
                # Window same size or no percentage data - use pixel offsets
                self.x = window_x + self.relative_x
                self.y = window_y + self.relative_y
                # Keep original region size
        else:
            # Window not found - warn but continue with last known position
            print(f"⚠️  Warning: Cannot find window '{self.window_app}' - using last known position")

    def set_initial_state(self):
        """Set the initial state to watch for changes"""
        self.initial_image = self.capture()
        # Save preview
        import os
        preview_dir = "previews"
        os.makedirs(preview_dir, exist_ok=True)
        preview_path = os.path.join(preview_dir, f"{self.name.replace(' ', '_')}_before.png")
        Image.fromarray(self.initial_image).save(preview_path)
        print(f"  📸 Saved preview: {preview_path}")
        print(f"  📐 Region: {self.width}×{self.height} pixels at ({self.x}, {self.y})")

    def set_target_state(self):
        """Set the target state that triggers automation"""
        self.target_image = self.capture()
        # Save preview
        import os
        preview_dir = "previews"
        os.makedirs(preview_dir, exist_ok=True)
        preview_path = os.path.join(preview_dir, f"{self.name.replace(' ', '_')}_after.png")
        Image.fromarray(self.target_image).save(preview_path)
        print(f"  📸 Saved preview: {preview_path}")
        print(f"  📐 Region: {self.width}×{self.height} pixels at ({self.x}, {self.y})")

        # Calculate and show difference
        if self.initial_image is not None and self.target_image is not None:
            difference = np.mean(np.abs(self.initial_image.astype(float) - self.target_image.astype(float)))
            similarity = 100 - (difference / 255 * 100)
            print(f"\n  🔍 State Comparison:")
            print(f"     Similarity: {similarity:.1f}%")
            if similarity > 95:
                print(f"     ⚠️  Warning: States are very similar - may not trigger reliably")
                print(f"     Tip: Make a more obvious change between BEFORE and AFTER")
            elif similarity < 50:
                print(f"     ✓ Excellent: {100-similarity:.1f}% different (very reliable trigger)")
            else:
                print(f"     ✓ Good: Acceptable difference detected")

    def compare_images(self, img1, img2, threshold=0.95):
        """
        Compare two images using template matching
        Returns similarity score (0-1)
        """
        if img1 is None or img2 is None:
            return 0.0

        # Convert to grayscale for comparison
        gray1 = cv2.cvtColor(img1, cv2.COLOR_RGB2GRAY)
        gray2 = cv2.cvtColor(img2, cv2.COLOR_RGB2GRAY)

        # Ensure images are the same size
        if gray1.shape != gray2.shape:
            return 0.0

        # Use template matching
        result = cv2.matchTemplate(gray1, gray2, cv2.TM_CCOEFF_NORMED)
        similarity = result[0][0]

        return similarity

    def check_for_change(self, threshold=0.95, debug=False, save_snapshots=False, snapshot_dir="monitoring_snapshots"):
        """
        Check if screen has changed from initial to target state
        Returns True if target state is detected
        """
        if self.initial_image is None or self.target_image is None:
            return False

        current = self.capture()

        # Check if current state matches target state
        target_similarity = self.compare_images(current, self.target_image, threshold)

        if debug:
            # Show real-time similarity
            print(f"[{self.name}] Similarity to TARGET: {target_similarity*100:.1f}% (need {threshold*100:.0f}%)", end='\r', flush=True)

        # Save snapshots if requested
        if save_snapshots:
            import os
            import time as time_module
            import glob
            os.makedirs(snapshot_dir, exist_ok=True)

            # Delete old snapshots to keep only the latest
            old_comparisons = glob.glob(os.path.join(snapshot_dir, "comparison_*.png"))
            old_currents = glob.glob(os.path.join(snapshot_dir, "current_*.png"))
            for old_file in old_comparisons + old_currents:
                try:
                    os.remove(old_file)
                except:
                    pass  # Ignore errors if file is in use

            timestamp = time_module.strftime('%Y%m%d_%H%M%S')

            # Save current capture
            current_path = os.path.join(snapshot_dir, f"current_{timestamp}.png")
            Image.fromarray(current).save(current_path)

            # Create a visual comparison (side by side)
            # This replaces the old one since we deleted above
            self._create_comparison_image(current, self.target_image, target_similarity,
                                         os.path.join(snapshot_dir, f"comparison_{timestamp}.png"))

        return target_similarity >= threshold

    def _create_comparison_image(self, current, target, similarity, output_path):
        """Create a side-by-side comparison image with diff highlight"""
        import os

        # Validate inputs
        if current is None or target is None:
            print(f"Warning: Cannot create comparison image - missing images")
            return None

        # Convert RGBA to RGB if needed
        if current.shape[2] == 4:
            current = current[:, :, :3]
        if target.shape[2] == 4:
            target = target[:, :, :3]

        # Create side-by-side comparison
        h, w = current.shape[:2]
        comparison = np.zeros((h, w * 3 + 40, 3), dtype=np.uint8)

        # Left: CURRENT
        comparison[:h, :w] = current

        # Middle: TARGET
        comparison[:h, w+20:w*2+20] = target

        # Right: DIFFERENCE (red shows differences)
        diff = np.abs(current.astype(float) - target.astype(float))
        diff_normalized = (diff / diff.max() * 255).astype(np.uint8) if diff.max() > 0 else diff.astype(np.uint8)
        diff_colored = np.zeros_like(current)
        diff_colored[:, :, 0] = diff_normalized[:, :, 0]  # Red channel shows difference
        comparison[:h, w*2+40:] = diff_colored

        # Add labels and similarity text
        from PIL import Image, ImageDraw, ImageFont
        img = Image.fromarray(comparison)
        draw = ImageDraw.Draw(img)

        # Try to use a font, fall back to default if not available
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
        except:
            font = ImageFont.load_default()

        # Labels
        draw.text((10, 10), "CURRENT", fill=(0, 255, 0), font=font)
        draw.text((w + 30, 10), "TARGET", fill=(255, 255, 0), font=font)
        draw.text((w*2 + 50, 10), "DIFFERENCE", fill=(255, 0, 0), font=font)

        # Similarity score
        color = (0, 255, 0) if similarity >= 0.85 else (255, 165, 0) if similarity >= 0.75 else (255, 0, 0)
        draw.text((10, h - 30), f"Similarity: {similarity*100:.1f}%", fill=color, font=font)

        img.save(output_path)
        return output_path

    def to_dict(self):
        """Convert region to dictionary for saving"""
        data = {
            'name': self.name,
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height
        }

        # Save window tracking info if available
        if self.is_window_relative:
            data['window_app'] = self.window_app
            data['window_title'] = self.window_title
            data['window_id'] = self.window_id
            data['relative_x'] = self.relative_x
            data['relative_y'] = self.relative_y

            # Save percentage-based tracking for scaling
            if self.relative_x_percent is not None:
                data['relative_x_percent'] = self.relative_x_percent
                data['relative_y_percent'] = self.relative_y_percent
                data['relative_width_percent'] = self.relative_width_percent
                data['relative_height_percent'] = self.relative_height_percent
                data['original_window_width'] = self.original_window_width
                data['original_window_height'] = self.original_window_height

        # Save image paths if images exist
        if self.initial_image is not None:
            data['initial_image_path'] = f"previews/{self.name.replace(' ', '_')}_before.png"
        if self.target_image is not None:
            data['target_image_path'] = f"previews/{self.name.replace(' ', '_')}_after.png"

        return data

    @classmethod
    def from_dict(cls, data):
        """Create region from dictionary"""
        region = cls(
            x=data['x'],
            y=data['y'],
            width=data['width'],
            height=data['height'],
            name=data['name'],
            window_app=data.get('window_app'),
            window_title=data.get('window_title'),
            window_id=data.get('window_id'),
            relative_x=data.get('relative_x'),
            relative_y=data.get('relative_y'),
            relative_x_percent=data.get('relative_x_percent'),
            relative_y_percent=data.get('relative_y_percent'),
            relative_width_percent=data.get('relative_width_percent'),
            relative_height_percent=data.get('relative_height_percent'),
            original_window_width=data.get('original_window_width'),
            original_window_height=data.get('original_window_height')
        )

        # Load images if paths are provided
        import os
        if 'initial_image_path' in data:
            initial_path = data['initial_image_path']
            if os.path.exists(initial_path):
                img = Image.open(initial_path)
                region.initial_image = np.array(img)
            else:
                print(f"Warning: Initial image not found: {initial_path}")

        if 'target_image_path' in data:
            target_path = data['target_image_path']
            if os.path.exists(target_path):
                img = Image.open(target_path)
                region.target_image = np.array(img)
            else:
                print(f"Warning: Target image not found: {target_path}")

        return region


class ScreenMonitor:
    """Manages multiple screen regions and monitors for changes"""

    def __init__(self):
        self.regions = []
        self.monitoring = False

    def add_region(self, region):
        """Add a new region to monitor"""
        self.regions.append(region)

    def remove_region(self, region):
        """Remove a region from monitoring"""
        if region in self.regions:
            self.regions.remove(region)

    def start_monitoring(self, callback, check_interval=0.5):
        """
        Start monitoring all regions
        callback: function to call when target state is detected
        check_interval: seconds between checks
        """
        self.monitoring = True

        while self.monitoring:
            for region in self.regions:
                if region.check_for_change():
                    callback(region)

            time.sleep(check_interval)

    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
