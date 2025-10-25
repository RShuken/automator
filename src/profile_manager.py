"""
Profile Manager Module
Handles saving and loading automation profiles
"""
import json
import os
from pathlib import Path
from .screen_monitor import ScreenRegion
from .automation_macro import AutomationMacro


class AutomationProfile:
    """A complete automation profile with regions and macros"""

    def __init__(self, name="Profile"):
        self.name = name
        self.region = None
        self.macro = None
        self.enabled = True
        self.check_interval = 0.5  # seconds between checks

    def to_dict(self):
        """Convert profile to dictionary for saving"""
        return {
            'name': self.name,
            'region': self.region.to_dict() if self.region else None,
            'macro': self.macro.to_dict() if self.macro else None,
            'enabled': self.enabled,
            'check_interval': self.check_interval
        }

    @classmethod
    def from_dict(cls, data):
        """Create profile from dictionary"""
        profile = cls(name=data['name'])

        if data.get('region'):
            profile.region = ScreenRegion.from_dict(data['region'])

        if data.get('macro'):
            profile.macro = AutomationMacro.from_dict(data['macro'])

        profile.enabled = data.get('enabled', True)
        profile.check_interval = data.get('check_interval', 0.5)

        return profile


class ProfileManager:
    """Manages saving and loading automation profiles"""

    def __init__(self, profiles_dir="profiles"):
        self.profiles_dir = Path(profiles_dir)
        self.profiles_dir.mkdir(exist_ok=True)
        self.profiles = []

    def add_profile(self, profile):
        """Add a new profile"""
        self.profiles.append(profile)

    def remove_profile(self, profile):
        """Remove a profile"""
        if profile in self.profiles:
            self.profiles.remove(profile)

    def save_profile(self, profile, filename=None):
        """Save a profile to disk"""
        if filename is None:
            filename = f"{profile.name.lower().replace(' ', '_')}.json"

        filepath = self.profiles_dir / filename

        with open(filepath, 'w') as f:
            json.dump(profile.to_dict(), f, indent=2)

        print(f"Profile saved: {filepath}")

    def load_profile(self, filename):
        """Load a profile from disk"""
        filepath = self.profiles_dir / filename

        if not filepath.exists():
            raise FileNotFoundError(f"Profile not found: {filepath}")

        with open(filepath, 'r') as f:
            data = json.load(f)

        profile = AutomationProfile.from_dict(data)
        print(f"Profile loaded: {filepath}")

        return profile

    def list_profiles(self):
        """List all available profile files"""
        profile_files = list(self.profiles_dir.glob("*.json"))
        return [f.name for f in profile_files]

    def load_all_profiles(self):
        """Load all profiles from disk"""
        self.profiles.clear()

        for filename in self.list_profiles():
            try:
                profile = self.load_profile(filename)
                self.profiles.append(profile)
            except Exception as e:
                print(f"Error loading profile {filename}: {e}")

        print(f"Loaded {len(self.profiles)} profiles")

    def save_all_profiles(self):
        """Save all profiles to disk"""
        for profile in self.profiles:
            try:
                self.save_profile(profile)
            except Exception as e:
                print(f"Error saving profile {profile.name}: {e}")

        print(f"Saved {len(self.profiles)} profiles")

    def get_enabled_profiles(self):
        """Get all enabled profiles"""
        return [p for p in self.profiles if p.enabled]
