"""Argument parsing and dispatch for the ``devkit`` CLI."""

import argparse
import sys

from . import __version__
from . import commands


def build_parser():
    parser = argparse.ArgumentParser(
        prog="devkit",
        description="DevKit - a small developer toolbox.",
    )
    parser.add_argument("--version", action="version", version="devkit {0}".format(__version__))

    subparsers = parser.add_subparsers(dest="command", metavar="command", required=True)

    p_ports = subparsers.add_parser("ports", help="List TCP listeners (port, PID, image)")
    p_ports.set_defaults(func=commands.cmd_ports)

    p_kill = subparsers.add_parser("killport", help="Kill the process listening on a port")
    p_kill.add_argument("port", type=int, help="TCP port number")
    p_kill.add_argument(
        "--yes", action="store_true", help="actually terminate (default is dry run)"
    )
    p_kill.set_defaults(func=commands.cmd_killport)

    p_serve = subparsers.add_parser("serve", help="Serve a directory over loopback HTTP")
    p_serve.add_argument("dir", nargs="?", default=".", help="directory to serve (default: cwd)")
    p_serve.add_argument("--port", type=int, default=8000, help="port to bind (0 = ephemeral)")
    p_serve.set_defaults(func=commands.cmd_serve)

    p_hash = subparsers.add_parser("hash", help="Hash a file or stdin")
    p_hash.add_argument("path", help="file path, or - for stdin")
    p_hash.add_argument("--algo", choices=("sha256", "md5"), default="sha256")
    p_hash.set_defaults(func=commands.cmd_hash)

    p_json = subparsers.add_parser("json", help="Validate and pretty-print JSON")
    p_json.add_argument("path", nargs="?", default="-", help="file path, or - for stdin (default)")
    p_json.set_defaults(func=commands.cmd_json)

    p_uuid = subparsers.add_parser("uuid", help="Generate UUIDs")
    p_uuid.add_argument("-n", type=int, default=1, help="number of UUIDs (default: 1)")
    p_uuid.set_defaults(func=commands.cmd_uuid)

    p_ip = subparsers.add_parser("ip", help="Show local IP addresses")
    p_ip.set_defaults(func=commands.cmd_ip)

    p_doctor = subparsers.add_parser("doctor", help="Environment diagnostics")
    p_doctor.set_defaults(func=commands.cmd_doctor)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = args.func(args)
        return 0 if result is None else int(result)
    except BrokenPipeError:
        try:
            sys.stdout.close()
        except Exception:
            pass
        return 1
    except KeyboardInterrupt:
        return 130
