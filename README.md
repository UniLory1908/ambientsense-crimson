# AmbientSense · CRIMSON

Indoor event detection on a Raspberry Pi 3 · Embedded Systems 2026/27

**Current milestone — offline replay.** Develop and test event rules on a laptop with Python 3.10+ and the standard library. The scenarios are synthetic. All thresholds are starting hypotheses.

## First run

```sh
git clone https://github.com/UniLory1908/ambientsense-crimson.git
cd ambientsense-crimson
python -m unittest discover -v
python main.py
python main.py --event D1
```

On Linux use `python3` if needed. In PyCharm open the repository root, select a Python interpreter, then run `main.py` or run unittest on the `test` folder. No GPIO package, network or board is needed for replay.

The sample CSV checks the wiring between software modules. All three detectors are placeholders and return False. **Zero events is expected on this branch until detection rules are added.** The offline tests cover the shared infrastructure only. They do not measure recognition accuracy.

## Selected events

All three are Advanced catalog events. Each person will take one track. Assignments are open.

| Event | Sensors | Module | Tests | Owner |
| --- | --- | --- | --- | --- |
| D1 · Person approaching and knocking on the table | PIR, HC-SR04, INMP441, MPU-6050 | [d1.py](src/detection/d1.py) | [test_d1.py](test/test_d1.py) | Unassigned |
| D2 · Person sitting down at the station | PIR, HC-SR04, MPU-6050 | [d2.py](src/detection/d2.py) | [test_d2.py](test/test_d2.py) | Unassigned |
| C5 · Light left on in an empty room | VEML7700, PIR, HC-SR04 | [c5.py](src/detection/c5.py) | [test_c5.py](test/test_c5.py) | Unassigned |

## Work on one event

For example, after taking D2, run these commands from the repository root. Replace D2 and d2 with the matching event ID for your track.

```sh
git switch -c event/d2
python main.py --event D2
python -m unittest test.test_d2 -v
```

1. Add your own tests in the matching test file. The template runs zero tests until you add them. Copy the sample to `scenarios/d2.csv` for your own inputs and run `python main.py scenarios/d2.csv --event D2`.
2. Work in your detector module. The runner creates one `Detector(config)` per selected event per run. It passes only your section of `config.json`. Add your parameters there.
3. Each call to `update(frame)` receives one [Frame](src/frame.py). Return `True` once per recognition. The runner handles JSON Lines logging in `runs/events.jsonl` and the mock OLED.
4. Run the full suite and open a pull request to `main`. Coordinate changes to the frame, runner or mocks with the group. Keep all code, comments, commits, issues and deliverables in English.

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

The replay adapter simulates sensor **features**. It does not emulate bus timing, waveforms or raw drivers. The real adapter must produce the same [Frame](src/frame.py) stream. See [the integration plan](PLAN.md) before connecting the kit.
