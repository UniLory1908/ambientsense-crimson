import argparse
import csv
import json
from contextlib import closing, ExitStack
from dataclasses import asdict
from pathlib import Path

from mock.station import MockOLED, replay
from src.detection import c5, d1, d2

DETECTORS = {"D1": d1.Detector, "D2": d2.Detector, "C5": c5.Detector}

ROOT = Path(__file__).resolve().parent


def load_config():
    return json.loads((ROOT / "config.json").read_text(encoding="utf-8"))


def detect(frames, config, event_code=None):
    codes = [event_code] if event_code else DETECTORS
    detectors = {code: DETECTORS[code](config[code]) for code in codes}
    for frame in frames:
        for code, detector in detectors.items():
            if detector.update(frame):
                yield {"type": code, "timestamp_ms": frame.ms, "features": asdict(frame)}


def record_frames(frames, file):
    writer = csv.writer(file)
    writer.writerow(["ms", "pir", "cm", "audio", "vibration_g", "lux"])
    for frame in frames:
        writer.writerow([frame.ms, int(frame.motion), frame.cm, frame.audio,
                         frame.vibration_g, frame.lux])
        yield frame


def main():
    parser = argparse.ArgumentParser(description="AmbientSense sensor input")
    parser.add_argument("scenario", type=Path, nargs="?", help="Feature CSV")
    parser.add_argument("--event", choices=DETECTORS, help="Run only one event module")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--raw", type=Path, help="D1 raw mock CSV")
    source.add_argument("--pi", action="store_true", help="D1 live Raspberry Pi input")
    parser.add_argument("--record", type=Path, help="Write frames to a new feature CSV")
    args = parser.parse_args()
    config = load_config()

    if args.raw or args.pi:
        if args.scenario or args.event not in (None, "D1"):
            parser.error("Raw and Pi inputs support D1 only. Omit the feature CSV.")
        args.event = "D1"

    if args.pi:
        if config["sensors"]["audio_device"] is None:
            parser.error("Select the INMP441 input device in config.json first")
        from src.sensors.station import pi_frames
        frames = pi_frames(config)
        name = "live-d1"
    elif args.raw:
        from mock.raw import raw_frames
        frames = raw_frames(args.raw, config)
        name = args.raw.name
    else:
        path = args.scenario or ROOT / "scenarios/demo.csv"
        frames = replay(path, config)
        name = path.name

    display = MockOLED()
    log = ROOT / config["log"]
    log.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with ExitStack() as stack:
        stack.enter_context(closing(frames))
        file = stack.enter_context(log.open("a", encoding="utf-8"))
        if args.record:
            trace = stack.enter_context(args.record.open("x", newline="", encoding="utf-8"))
            frames = record_frames(frames, trace)
        try:
            for event in detect(frames, config, args.event):
                event["scenario"] = name
                file.write(json.dumps(event) + "\n")
                file.flush()
                display.show(config[event["type"]]["label"], event["timestamp_ms"])
                count += 1
        except KeyboardInterrupt:
            print("Acquisition stopped.")
    print(f"Events detected: {count}")


if __name__ == "__main__":
    main()
