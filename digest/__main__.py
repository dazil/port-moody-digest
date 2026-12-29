import argparse
import sys

from . import build, newsletter, pipeline


def main() -> int:
    parser = argparse.ArgumentParser(prog="digest", description=__doc__)
    parser.add_argument("command", choices=["fetch", "build", "run", "newsletter"],
                        help="fetch = update data/, build = render dist/, run = both, "
                             "newsletter = hand this week's issue to the mailing list if it is due")
    parser.add_argument("--only", metavar="SOURCE_ID", help="fetch a single source")
    parser.add_argument("--preview", metavar="FILE",
                        help="with newsletter: write the issue to FILE and send nothing")
    args = parser.parse_args()

    code = 0
    if args.command == "newsletter":
        return newsletter.preview(args.preview) if args.preview else newsletter.run()
    if args.command in ("fetch", "run"):
        code = pipeline.fetch_all(only=args.only)
    if args.command in ("build", "run"):
        build.build_site()
    return code


if __name__ == "__main__":
    sys.exit(main())
