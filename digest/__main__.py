import argparse
import sys

from . import build, pipeline


def main() -> int:
    parser = argparse.ArgumentParser(prog="digest", description=__doc__)
    parser.add_argument("command", choices=["fetch", "build", "run"],
                        help="fetch = update data/, build = render dist/, run = both")
    parser.add_argument("--only", metavar="SOURCE_ID", help="fetch a single source")
    args = parser.parse_args()

    code = 0
    if args.command in ("fetch", "run"):
        code = pipeline.fetch_all(only=args.only)
    if args.command in ("build", "run"):
        build.build_site()
    return code


if __name__ == "__main__":
    sys.exit(main())
