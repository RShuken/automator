# Interactive Automation Demo - See It Work!

This is a **complete, self-contained demo** that shows you the monitoring and automation performing REAL actions.

## What This Demo Does

1. **Creates a test window** with interactive elements:
   - State indicator (RED/GREEN trigger area)
   - Clickable button with counter
   - Text input field
   - Number counter

2. **Lets YOU choose** which action to automate:
   - Option 1: Click the button automatically
   - Option 2: Type text in the field automatically
   - Option 3: Increment the counter automatically

3. **Automatically captures** BEFORE/AFTER states

4. **Starts monitoring** and shows you:
   - Real-time similarity percentages in terminal
   - Visual comparison images (CURRENT vs TARGET vs DIFF)
   - The automation ACTUALLY PERFORMING the chosen action!

5. **Demonstrates real automation** - watch the button click itself, text appear automatically, or counter increment on its own!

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
          INTERACTIVE AUTOMATION DEMO
======================================================================

This demo will:
  1. Show you a window with interactive elements
  2. Let you choose which action to automate
  3. Capture BEFORE/AFTER states automatically
  4. Start monitoring and PERFORM the automation!

Press Enter to start...

======================================================================
STEP 2: Choose what action to automate...
======================================================================

When the state changes from RED→GREEN, the automation will:

Available actions:
  1. Click the 'Click Me!' button
  2. Type 'Hello from automation!' in the text field
  3. Increment the counter by 1

Enter your choice (1-3): 1

✓ You chose: Click the 'Click Me!' button

[... automatic setup continues ...]

======================================================================
🚀 MONITORING ACTIVE - AUTOMATION READY!
======================================================================

Now watch closely:
  1. Click the 'Click to Trigger Automation' button (turns GREEN)
  2. Watch the automation perform: Click the 'Click Me!' button
  3. Click again to toggle back to RED, then GREEN again
  4. Each time you go to GREEN, automation fires!

[Demo Region] Similarity to TARGET: 24.7% (need 85%)

[... you click the blue button ...]

🎯 ==================================================================
🎯  AUTOMATION TRIGGERED - PERFORMING ACTION!
🎯 ==================================================================

  Similarity: 89.3%
  Action: Click the 'Click Me!' button

  ✓ Action completed! (Trigger #1)

[... the green button clicks itself and counter increments! ...]
```

### Demo Window:
You'll see a window with:
- **RED/GREEN indicator box** (trigger area)
- **Blue "Click to Trigger Automation" button** (turns state RED→GREEN)
- **Green "Click Me!" button** - Automation can click this!
- **Text field** - Automation can type here!
- **Counter** - Automation can increment this!

Watch the automation ACTUALLY perform actions on these elements!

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
