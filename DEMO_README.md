# Monitoring Demo - See It Work!

This is a **complete, self-contained demo** that shows you the monitoring and automation working end-to-end.

## What This Demo Does

1. **Creates a test window** with a button that changes colors
   - BEFORE state: RED box saying "STATE: BEFORE"
   - AFTER state: GREEN box saying "STATE: AFTER"

2. **Automatically captures both states** so you don't have to

3. **Starts monitoring** and shows you:
   - Real-time similarity percentages in terminal
   - Visual comparison images (CURRENT vs TARGET vs DIFF)
   - Automatic trigger when you click the button

4. **Demonstrates the trigger firing** when state changes from BEFORE to AFTER

## How to Run

```bash
cd /Users/shuken/AI/coding/automator
source venv/bin/activate
python demo_monitoring.py
```

## What You'll See

### Terminal Output:
```
======================================================================
               MONITORING DEMO - STEP BY STEP
======================================================================

This demo will:
  1. Show you a test window with BEFORE/AFTER states
  2. Walk you through capturing both states
  3. Create a test automation
  4. Start monitoring and show it working!

Press Enter to start...

======================================================================
STEP 1: Creating demo window...
======================================================================
✓ Demo window opened!
  You should see a window with a RED box saying 'STATE: BEFORE'

Position the window where you want it, then press Enter...

[... steps continue ...]

======================================================================
MONITORING ACTIVE!
======================================================================

Now click the 'Click to Change State' button in the demo window
to toggle to AFTER state (GREEN) and watch the automation trigger!

Snapshot saved to: monitoring_snapshots/comparison_*.png
You can open this image to see the visual comparison!

Press Ctrl+C to stop monitoring
======================================================================

[Demo Region] Similarity to TARGET: 32.5% (need 85%)

[... click the button in the window ...]

🎯 ====================================================================
🎯  AUTOMATION TRIGGERED!
🎯 ====================================================================

  Similarity: 91.2%
  State change detected: BEFORE → AFTER
  Trigger count: 1

  ✓ In a real automation, your actions would execute here!
    (clicks, typing, etc.)

======================================================================

👀 Monitoring resumed...
```

### Demo Window:
- You'll see a window with a big colored box
- Click the button to toggle between RED (BEFORE) and GREEN (AFTER)
- Each time you toggle to GREEN, the automation triggers!

### Visual Snapshot:
- While monitoring, open: `monitoring_snapshots/comparison_*.png`
- You'll see the live comparison image updating every 0.5 seconds
- Watch how the similarity percentage changes as you click the button!

## What to Watch For

1. **Similarity Percentage**:
   - When RED (BEFORE): ~30-40% similarity to target
   - When GREEN (AFTER): ~90-95% similarity to target
   - When crosses 85% threshold → TRIGGERS!

2. **Trigger Message**:
   - Big colored box in terminal
   - Shows exactly when automation would execute
   - Counts how many times it triggered

3. **Visual Snapshot**:
   - LEFT panel: What program sees RIGHT NOW
   - MIDDLE panel: Your TARGET (AFTER) state
   - RIGHT panel: RED highlights show differences
   - Bottom: Similarity percentage

## Interactive Testing

Once monitoring is active:

1. **Try clicking multiple times** - See it trigger each time you go to GREEN
2. **Leave on RED** - Watch similarity stay low (30-40%)
3. **Toggle to GREEN** - Watch similarity jump to 90%+ and trigger!
4. **Open the snapshot image** - See visual comparison updating live

## Stop the Demo

Press **Ctrl+C** in the terminal to stop monitoring and close the demo.

## This Proves

✓ Monitoring is working and checking every 0.5 seconds
✓ State comparison is accurate
✓ Triggers fire when similarity crosses threshold
✓ Debug output shows real-time similarity
✓ Visual snapshots show what program sees

Once you see this working, you'll understand exactly how to create your own automations!
