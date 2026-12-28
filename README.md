# AmbientSense · CRIMSON

Indoor event detection on a Raspberry Pi 3 · Embedded Systems 2026/27

**Current milestone — offline replay.** Develop and test event rules on a laptop with Python 3.10+ and the standard library. The scenarios are synthetic. All thresholds are starting hypotheses.

## First run

```sh
git clone https://github.com/UniLory1908/ambientsense-crimson.git
cd ambientsense-crimson
python -m unittest discover -v
python main.py
python main.py scenarios/negative.csv
```

On Linux use `python3` if needed. In PyCharm open the repository root, select a Python interpreter, then run `main.py` or run unittest on the `test` folder. No GPIO package, network or board is needed for replay.

The demo should print **Approach + knock** at 1500 ms, **Keyboard typing** at 2600 ms and **Light left on** at 8000 ms. The second trace should print zero events. The mock OLED prints to the terminal. Each run appends detections to `runs/events.jsonl`. Timestamps start at the beginning of each trace.

## Three parallel work tracks

Proposed catalog choices, pending bench tests. All are Advanced. Approach and knock are internal stages of D1. We do not submit A1 or B1 separately.

| Track | Detection rule | First challenge |
| --- | --- | --- |
| [D1](src/detection/d1.py) · approach and knock | PIR motion plus three decreasing HC-SR04 distances, then a strong INMP441 peak paired with a strong MPU-6050 vibration | Approach, then clap without touching the table. Try a knock after the deadline. |
| [B5](src/detection/b5.py) · typing | Repeated weak microphone and table vibration peaks in a sliding window | Play typing audio through a speaker off the table. Compare real typing with light taps and dragging. |
| [C5](src/detection/c5.py) · light left on | VEML7700 stays bright while PIR is quiet and range stays near the empty background | Leave a stationary person in the beam. A missing echo must invalidate the interval. |

Start with one track per person. Use a branch such as `event/d1`, change its module and matching test, and open a pull request to `main`. Contributors without write access can fork first. Keep code, comments, issues and submission materials in English. Agree on changes to the shared frame before editing all three tracks.

## Write a scenario

Copy [demo.csv](scenarios/demo.csv) to a new file under `scenarios/`, edit the rows and pass the path to `python main.py`. Each row is a synchronized feature frame. Time advances by reading the next row. No sleeps or hardware imports occur.

| Column | Meaning |
| --- | --- |
| ms | Strictly increasing integer milliseconds on one clock |
| pir | 0 or 1, applied to the configured virtual BOARD pin via [mock.GPIO](mock/GPIO.py) |
| cm | Distance in centimetres. Blank or outside 2–400 means unknown |
| audio | Normalized acoustic peak from 0 to 1 |
| vibration_g | Dynamic acceleration peak in g after gravity removal |
| lux | Light level in lux |

Pair peaks in the same frame and represent each physical impulse once. Use zero for quiet intervals. Include regular frames while measuring absence. [config.json](config.json) sets thresholds, windows, display labels, log destination and the simulated PIR pin. For example, change the 1500 ms and 1600 ms vibrations to zero in a copy. Only B5 and C5 should survive.

The replay adapter simulates sensor **features**. It does not emulate bus timing, waveforms or raw drivers. The real adapter must produce the same [Frame](src/frame.py) stream. See [the integration plan](PLAN.md) before connecting the kit.
