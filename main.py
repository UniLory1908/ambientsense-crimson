import argparse
import json
from dataclasses import asdict
from pathlib import Path

from mock.station import MockOLED, replay
from src.detection.b5 import Typing
from src.detection.c5 import LightLeftOn
from src.detection.d1 import ApproachKnock

ROOT = Path(__file__).resolve().parent


def load_config():
    return json.loads((ROOT / "config.json").read_text(encoding="utf-8"))


def detect(frames, config):
    detectors = {
        "D1": ApproachKnock(config["D1"]),
        "B5": Typing(config["B5"]),
        "C5": LightLeftOn(config["C5"]),
    }
    for frame in frames:
        for code, detector in detectors.items():
            if detector.update(frame):
                yield {"type": code, "timestamp_ms": frame.ms, "features": asdict(frame)}


def main():
    parser = argparse.ArgumentParser(description="Replay synthetic Raspberry Pi inputs")
    parser.add_argument("scenario", type=Path, nargs="?", default=ROOT / "scenarios/demo.csv")
    args = parser.parse_args()
    config = load_config()
    display = MockOLED()
    log = ROOT / config["log"]
    log.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with log.open("a", encoding="utf-8") as file:
        for event in detect(replay(args.scenario, config), config):
            event["scenario"] = args.scenario.name
            file.write(json.dumps(event) + "\n")
            display.show(config[event["type"]]["label"], event["timestamp_ms"])
            count += 1
    print(f"Replay complete. Events detected: {count}")


if __name__ == "__main__":
    main()
