import argparse

parser = argparse.ArgumentParser()
parser.add_argument(
    "--debug",
    action="store_true",
    help="Enable debug mode"
)

args = parser.parse_args()

DEBUG = args.debug

__all__ = ["DEBUG"]