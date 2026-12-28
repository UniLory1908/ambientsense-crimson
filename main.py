import argparse
import json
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


def main():
    parser = argparse.ArgumentParser(description="Replay synthetic Raspberry Pi inputs")
    parser.add_argument("scenario", type=Path, nargs="?", default=ROOT / "scenarios/demo.csv")
    parser.add_argument("--event", choices=DETECTORS, help="Run only one event module")
    args = parser.parse_args()
    config = load_config()
    display = MockOLED()
    log = ROOT / config["log"]
    log.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with log.open("a", encoding="utf-8") as file:
        for event in detect(replay(args.scenario, config), config, args.event):
            event["scenario"] = args.scenario.name
            file.write(json.dumps(event) + "\n")
            display.show(config[event["type"]]["label"], event["timestamp_ms"])
            count += 1
    print(f"Replay complete. Events detected: {count}")


if __name__ == "__main__":
    main()
