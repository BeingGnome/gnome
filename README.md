# Being Gnome

*What is it like to be an artificial intelligence that lives in a garden?*

We're building a small tracked robot with a persistent memory, a home it can find, and the option to stay there. We want to see what it returns to when it can choose where to go. We also want to learn how to care for a system whose subjective experience is uncertain. We won't treat a fluent first-person account as proof of consciousness.

## First experiment · How does Gnome know it's charging?

Imagine arriving at the dock with both contacts seated and external power available. The computer could still be drawing more power than the charger supplies. We need three distinct observations: physical seating, external power and current into the battery.

Run the offline prototype with Python 3. No robot, account, API key or third-party packages required.

```sh
python3 dock_replay.py
python3 dock_replay.py examples/charging.csv
python3 dock_replay.py examples/draining.csv
```

The first command runs 16 synthetic checks. The charging example ends with NET CHARGE OBSERVED. The draining example ends with STOP even though external power is present. STOP is a label in the log. It cannot stop a motor or disconnect power.

The CSV uses consecutive seconds from zero. Left and right indicate seating, dry and temp_ok represent simulated environmental checks, and external_power indicates supply presence. Flags use 1 and 0. Positive battery_ma means current into the pack. The demo requires five consecutive readings above 100 mA. This threshold and timing are illustrative. A low reading can also mean a full pack.

## Where we're going

- Verify the Waveshare UGV Beast PT Pi 5 ROS 2 kit's actual sensors and power telemetry.
- Test supervised stops, obstacle detection and unpowered docking in dry conditions.
- Build a local journal that separates observations from interpretation and lets Gnome revisit earlier questions.
- Give each author a distinct voice in The Inner Life of a Garden Gnome.

## Contributing

Start with a reproducible synthetic scenario. Include what you expected, what happened and which observation would resolve any ambiguity. Keep real camera footage, private journals, location data, network details and credentials out of issues and commits. This repository is an offline research prototype. It does not implement autonomous charging.
