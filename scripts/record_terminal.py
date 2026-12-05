#!/usr/bin/env python3
"""Record actual command output as asciicast v2; no shell or synthetic frames.

Usage: python3 scripts/record_terminal.py --output run.cast -- python3 tool.py
This is an output-only recording of a noninteractive CLI, not a desktop video.
"""
import argparse
import datetime
import json
from pathlib import Path
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("provide a command after --")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    process = None
    try:
        with args.output.open("x", encoding="utf-8") as handle:
            header = {"version": 2, "width": 100, "height": 35, "timestamp": int(datetime.datetime.now(datetime.timezone.utc).timestamp()), "title": "Actual noninteractive CLI execution"}
            handle.write(json.dumps(header) + "\n")
            started = time.monotonic()
            process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in process.stdout:
                handle.write(json.dumps([round(time.monotonic() - started, 6), "o", line]) + "\n")
                handle.flush()
                sys.stdout.write(line)
            return process.wait()
    except (OSError, KeyboardInterrupt) as exc:
        print(f"recording failed: {type(exc).__name__}", file=sys.stderr)
        return 1
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    sys.exit(main())
