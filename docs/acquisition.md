# D1 sensor acquisition

Use Python 3.10+ in the project root. The PC runs the drivers against simulated inputs. No Pi package is required for these checks.

## First experiment

```sh
python -m unittest test.test_sensors test.test_acquisition -v
python main.py --raw scenarios/d1_raw.csv --record runs/first.csv
python main.py runs/first.csv --event D1
```

Both commands should print one notification at **1240 ms**. Choose a new output name for each capture. Recording refuses to overwrite an existing file. The CSV stores features, so it contains no speech samples.

Open [the input trace](../scenarios/d1_raw.csv) alongside the recorded file. The first Echo lasts 13700 microseconds. The round trip is 469.91 cm, so the object is about 235 cm away. At 1200 ms a negative microphone sample produces a peak of about 0.84. At 1240 ms the Z axis rises from 16384 to 24576 counts. The change is 0.5 g. The detector pairs the peaks 40 ms apart.

**Try a negative case.** In a copy of the input, change the Z count at 1240 ms to 16384. Run the copy with `--raw`. Expect zero events. The later sound and vibration are already 300 ms apart.

## Where the measurements come from

| Input | PC double | Driver output |
| --- | --- | --- |
| PIR | Digital pin set from pir | Motion flag |
| HC-SR04 | Echo transitions and a simulated clock driven by echo_us | Distance in cm, or unknown for a blank Echo, timeout or invalid distance |
| MPU-6050 | ax, ay, az signed counts encoded as six big-endian register bytes | Magnitude of acceleration after subtracting the gravity estimate |
| INMP441 | left_pcm and right_pcm placed at the start of an otherwise silent stereo block | Absolute peak in the selected channel divided by 2³¹ |

[Raw replay](../mock/raw.py) uses sparse, independent observations and a simulated pulse clock. It exercises conversions, GPIO calls and the D1 decision. It does not reproduce OS scheduling, physical bus timing, real audio waveforms or electrical faults. The [live reader](../src/sensors/station.py) uses the same drivers. A worker handles Echo separately. The main loop reads one audio block, one acceleration sample and PIR per frame. The latest range expires after 150 ms by default. Frames use elapsed monotonic time at the start of the read cycle with a minimum 1 ms step. This approximates alignment. Check input latency and missed impacts on the Pi.

## Raspberry Pi 3 bench checklist

1. Check the actual kit and wiring with the power off. The provisional **physical BOARD** pins are PIR 11, Trigger 18 and Echo 16. **Use a voltage divider on the 5 V Echo line before connecting to the Pi.** See the [GPIO Zero wiring instructions](https://gpiozero.readthedocs.io/en/rtd/api_input.html#distancesensor-hc-sr04) and the [HC-SR04 data sheet](https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf).
2. Enable I²C. Confirm the [MPU-6050](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6000-Register-Map.pdf) on bus 1 at 0x68 (104 in JSON) or adjust the address. Fasten the board to the table and keep it still at startup. The first sample initializes gravity. Subsequent samples update each axis by a fraction of the difference from the current estimate.
3. Configure an [I²S capture device](https://pip-assets.raspberrypi.com/categories/1259-audio-camera-and-display/documents/RP-009699-WP-1-Using%20the%20I2S%20peripherals%20on%20Raspberry%20Pi%20SBCs.pdf) for the [INMP441](https://invensense.tdk.com/wp-content/uploads/2015/02/INMP441.pdf) on the installed Pi OS image. The driver expects PortAudio to deliver stereo signed int32 PCM at 48 kHz, with the microphone signal aligned to full scale. Confirm the active left or right slot. A Python install alone cannot configure the kernel capture device.
4. Install PortAudio and the Pi Python dependencies. Use a virtual environment on Raspberry Pi OS. The commands below assume a Debian-based image and a working capture driver.

```sh
sudo apt install python3-venv python3-dev build-essential libportaudio2
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-pi.txt
python -m sounddevice
```

5. In [config.json](../config.json), set `sensors.audio_device` to the verified input index and `audio_channel` to 0 for left or 1 for right. The default null device deliberately stops live mode. The 240-sample block spans 5 ms at 48 kHz. A short read or audio overflow stops capture rather than inventing measurements.
6. Run `python main.py --pi --record runs/bench01.csv`. Stop with Ctrl+C. Inspect the trace for plausible distances, PIR transitions, quiet baseline, and peak separation during knocks and arm contacts. Replay using `python main.py runs/bench01.csv --event D1`. Measure the real sensor rates and tune thresholds before the demo.

**Scope.** Raw and live modes currently serve D1 only. The lux column is an unused zero placeholder. Do not feed a D1 capture to C5. The OLED is still simulated. Physical acquisition, calibration and integration with D2 and C5 remain unverified.
