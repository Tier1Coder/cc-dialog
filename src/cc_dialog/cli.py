"""Command-line entry point: `cc-dialog setup | serve`."""

import argparse
import json
import shutil
import sys
from pathlib import Path


def cmd_setup(args: argparse.Namespace) -> int:
    from cc_dialog import models

    def progress(done: int, total: int) -> None:
        print(f"\r  {done >> 20} / {total >> 20} MiB", end="", flush=True)

    print("supertonic:")
    models.ensure("supertonic", progress)
    print(f"\n  licence: {models.MODELS['supertonic'].licence}")
    return 0


def fail(message: str) -> int:
    print(json.dumps({"event": "error", "message": message}), flush=True)
    return 1


def cmd_serve(args: argparse.Namespace) -> int:
    from cc_dialog import audio, serve

    if args.fake:
        speaker = audio.Speaker(None, args.lang, fake=True, say_log=args.say_log, delay=args.delay)
        return serve.serve(speaker, sys.stdin, sys.stdout)
    if not args.output_dir and not shutil.which("pw-play"):
        return fail("pw-play not found; install pipewire-bin")
    if audio.missing_models(["supertonic"]):
        from cc_dialog import models

        print(
            json.dumps({"event": "status", "message": "downloading voice model (~130 MB)"}),
            flush=True,
        )
        try:
            models.ensure("supertonic")
        except (OSError, ValueError) as e:
            return fail(f"voice model download failed: {e}")
    speaker = audio.load(args.lang, args.output_dir, args.timings)
    return serve.serve(speaker, sys.stdin, sys.stdout)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cc-dialog")
    sub = parser.add_subparsers(dest="command", required=True)

    setup = sub.add_parser("setup", help="download the speech model")
    setup.set_defaults(handler=cmd_setup)

    serve = sub.add_parser("serve", help="run the sidecar")
    serve.add_argument("--fake", action="store_true", help="log said text instead of playing it")
    serve.add_argument("--say-log", type=Path, metavar="FILE", help="fake mode: append said text")
    serve.add_argument("--delay", type=float, default=0.0, help="fake mode: seconds per say")
    serve.add_argument("--lang", default="pl", help="default language (pl or en)")
    serve.add_argument("--output-dir", type=Path, metavar="DIR", help="write WAVs, do not play")
    serve.add_argument("--timings", type=Path, metavar="FILE", help="append latency JSON lines")
    serve.set_defaults(handler=cmd_serve)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
