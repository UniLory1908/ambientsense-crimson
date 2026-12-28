# AmbientSense · CRIMSON

Indoor event detection on a Raspberry Pi 3 · Embedded Systems 2026/27

**Current milestone — D1 sensor acquisition and offline replay.** Develop and test event rules on a laptop with Python 3.10+ and the standard library. The scenarios are synthetic. All thresholds are starting hypotheses.

## First run

```sh
git clone https://github.com/UniLory1908/ambientsense-crimson.git
cd ambientsense-crimson
python -m unittest discover -v
python main.py
python main.py scenarios/d1.csv --event D1
python main.py --raw scenarios/d1_raw.csv
```

On Linux use `python3` if needed. In PyCharm open the repository root, select a Python interpreter, then run `main.py` or run unittest on the `test` folder. No GPIO package, network or board is needed for replay.

The default sample checks the input pipeline and produces no events. The [D1 replay](docs/d1.md) should report two visits at 1240 ms and 4750 ms. D2 and C5 are still templates. The tests use synthetic inputs. Real sensor calibration is pending.

The [raw sensor exercise](docs/acquisition.md) starts one step earlier. It converts mock GPIO pulses, I²C registers and stereo PCM into frames and should report one D1 event at 1240 ms. Use `--record runs/first.csv` to save those frames. The optional Raspberry Pi input is implemented but has not been tested on the board.

## Selected events

All three are Advanced catalog events.

| Event | Sensors | Module | Tests | Owner |
| --- | --- | --- | --- | --- |
| D1 · Person approaching and knocking on the table | PIR, HC-SR04, INMP441, MPU-6050 | [d1.py](src/detection/d1.py) | [test_d1.py](test/test_d1.py) | Lorenzo |
| D2 · Person sitting down at the station | PIR, HC-SR04, MPU-6050 | [d2.py](src/detection/d2.py) | [test_d2.py](test/test_d2.py) | Alaa |
| C5 · Light left on in an empty room | VEML7700, PIR, HC-SR04 | [c5.py](src/detection/c5.py) | [test_c5.py](test/test_c5.py) | Clement |

## Working on D2 and C5

The D1 changes keep the existing [Frame](src/frame.py) and `Detector.update(frame)` interface. If you have already started, keep your branch and your code. The runner supplies all inputs. Reuse the [sensor drivers](src/sensors/) during integration instead of opening GPIO or I²C inside a detector.

| Track | Use these frame fields | Include this negative case |
| --- | --- | --- |
| Alaa · D2 | `ms`, `motion`, `cm`, `vibration_g` | Approach and knock instead of sitting down. Compare with [D1's two visits](scenarios/d1.csv). |
| Clement · C5 | `ms`, `motion`, `cm`, `lux` | Leave the light on with a stationary person in the beam. A missing distance (`None`) is unknown, not evidence that the room is empty. |

Use **feature CSVs** for both tracks. The `--raw` and `--pi` modes currently run D1 only. Their lux value is a placeholder. Use synthetic lux values for C5 until the VEML7700 is integrated.

1. For a new branch, start from the latest `main` and run `git switch -c event/d2` or `git switch -c event/c5`. If your branch already exists, commit your work first and merge `origin/main` after fetching updates.
2. Copy [demo.csv](scenarios/demo.csv) to `scenarios/d2.csv` or `scenarios/c5.csv`. Add your own positive and negative examples. Write tests in the matching test file. Empty templates run zero tests.
3. Edit your detector and only your event section of [config.json](config.json). The runner passes that section to `Detector(config)` once per run. Return `True` once per recognition. The runner handles logging and the mock OLED.
4. Run your pair of commands below, then `python -m unittest discover -v`. Open a pull request to `main` with expected results. Keep code, comments, commits and documentation in English.

```sh
# Alaa
python main.py scenarios/d2.csv --event D2
python -m unittest test.test_d2 -v

# Clement
python main.py scenarios/c5.csv --event C5
python -m unittest test.test_c5 -v
```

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

The replay adapter simulates sensor **features**. It does not emulate bus timing, waveforms or raw drivers. The D1 acquisition adapter produces the same [Frame](src/frame.py) stream. See [the integration plan](PLAN.md) before connecting the kit.
