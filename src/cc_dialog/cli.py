"""Command-line entry point: `cc-dialog setup | bench | serve`."""

import argparse
import sys
from pathlib import Path

ALL_MODELS = "parakeet,whisper,vad,supertonic"


def split(value: str) -> list[str]:
    return [x for x in value.split(",") if x]


def cmd_setup(args: argparse.Namespace) -> int:
    from cc_dialog import models

    def progress(done: int, total: int) -> None:
        print(f"\r  {done >> 20} / {total >> 20} MiB", end="", flush=True)

    for name in args.models:
        print(f"{name}:")
        models.ensure(name, progress)
        print(f"\n  licence: {models.MODELS[name].licence}")
    return 0


def cmd_bench(args: argparse.Namespace) -> int:
    from cc_dialog import bench

    match args.bench_command:
        case "record":
            return bench.run_record(args.start, args.sentences)
        case "stt":
            return bench.run_stt(args.models)
        case "stt-worker":
            return bench.run_stt_worker(args.model)
        case _:
            return bench.run_tts(args.count)


def cmd_serve(args: argparse.Namespace) -> int:
    from cc_dialog import serve

    if not args.fake:
        print("cc-dialog serve: real audio arrives in stage 3", file=sys.stderr)
        return 2
    return serve.serve(serve.FakeBackend(args.fake, args.say_log), sys.stdin, sys.stdout)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cc-dialog")
    sub = parser.add_subparsers(dest="command", required=True)

    setup = sub.add_parser("setup", help="download models")
    setup.add_argument("--models", type=split, default=split(ALL_MODELS))
    setup.set_defaults(handler=cmd_setup)

    bench = sub.add_parser("bench", help="speech benchmark")
    bsub = bench.add_subparsers(dest="bench_command", required=True)
    record = bsub.add_parser("record", help="record the benchmark sentences")
    record.add_argument("--from", dest="start", metavar="ID")
    record.add_argument("--sentences", type=Path, default=Path("evals/speech/sentences.tsv"))
    stt = bsub.add_parser("stt", help="compare speech-to-text models")
    stt.add_argument("--models", type=split, default=["parakeet", "whisper"])
    worker = bsub.add_parser("stt-worker", help="internal: transcribe in a child process")
    worker.add_argument("--model", required=True, choices=["parakeet", "whisper"])
    tts = bsub.add_parser("tts", help="blind listening test")
    tts.add_argument("--count", type=int, default=5)
    bench.set_defaults(handler=cmd_bench)

    serve = sub.add_parser("serve", help="run the sidecar")
    serve.add_argument("--fake", type=Path, metavar="SCRIPT", help="play utterances from SCRIPT")
    serve.add_argument(
        "--say-log", type=Path, metavar="PATH", help="append spoken text (fake mode)"
    )
    serve.set_defaults(handler=cmd_serve)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
