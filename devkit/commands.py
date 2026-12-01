"""Implementations of the ``devkit`` subcommands."""

import functools
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import uuid as uuid_mod
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from . import terminal
from . import winutil

_CHUNK = 1024 * 1024


def cmd_ports(args):
    rows = winutil.list_listeners()
    print("PORT  PID  IMAGE")
    for port, pid, image in rows:
        print("{0}  {1}  {2}".format(port, pid, image or "?"))
    return 0


def _refusal_reason(pid, image):
    if pid in (0, 4):
        return "PID {0} is a protected system process".format(pid)
    if pid == os.getpid():
        return "refusing to kill the devkit process itself"
    if pid == os.getppid():
        return "refusing to kill the parent process"
    if not image or image == "?":
        return "cannot resolve the image path"
    windir = os.path.normcase(
        os.path.abspath(os.environ.get("SystemRoot", r"C:\Windows"))
    )
    norm = os.path.normcase(os.path.abspath(image))
    if norm == windir or norm.startswith(windir + os.sep):
        return "image path {0} is under C:\\Windows".format(image)
    return None


def cmd_killport(args):
    port = args.port
    matches = [e for e in winutil.list_listeners() if e[0] == port]
    if not matches:
        print("error: no process listening on port {0}".format(port), file=sys.stderr)
        return 1

    _, pid, image = matches[0]
    reason = _refusal_reason(pid, image)
    if reason:
        print(
            terminal.style(
                "error: refusing to kill PID {0}: {1}".format(pid, reason),
                "red",
                sys.stderr,
            ),
            file=sys.stderr,
        )
        return 1

    if not args.yes:
        print(
            terminal.style(
                "Would terminate PID {0} ({1}) on port {2}".format(
                    pid, image or "?", port
                ),
                "yellow",
            )
        )
        return 0

    # Re-check immediately before killing: the listener may have exited and the
    # PID been reused (TOCTOU race). This shrinks, but cannot eliminate, the
    # window between the check and TerminateProcess.
    fresh = [e for e in winutil.list_listeners() if e[0] == port]
    if not fresh:
        print(
            "error: port {0} is no longer in use; nothing to kill".format(port),
            file=sys.stderr,
        )
        return 1
    current_pid = fresh[0][1]
    if current_pid != pid:
        print(
            "error: port {0} is now held by PID {1} (was {2}); aborting".format(
                port, current_pid, pid
            ),
            file=sys.stderr,
        )
        return 1

    ok, err = winutil.terminate_pid(pid)
    if not ok:
        print("error: could not terminate PID {0}: {1}".format(pid, err), file=sys.stderr)
        return 1
    print(terminal.style("Terminated PID {0} ({1})".format(pid, image or "?"), "green"))
    return 0


class ReuseDisabledHTTPServer(ThreadingHTTPServer):
    """Threading HTTP server that never sets SO_REUSEADDR and binds exclusively."""

    allow_reuse_address = False
    allow_reuse_port = False

    def server_bind(self):
        # Bind exclusively so a second bind on an in-use port fails even when the
        # existing socket set SO_REUSEADDR. Must run before super().server_bind()
        # (which performs the bind) and never after setting SO_REUSEADDR
        # (WSAEINVAL). We never set SO_REUSEADDR at all.
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            try:
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            except OSError:
                pass
        super().server_bind()


def cmd_serve(args):
    directory = os.path.abspath(args.dir)
    if not os.path.isdir(directory):
        print("error: {0} is not a directory".format(args.dir), file=sys.stderr)
        return 1

    handler = functools.partial(SimpleHTTPRequestHandler, directory=directory)
    try:
        server = ReuseDisabledHTTPServer(("127.0.0.1", args.port), handler)
    except OSError as exc:
        print(
            "error: could not bind 127.0.0.1:{0}: {1}".format(args.port, exc),
            file=sys.stderr,
        )
        return 1

    actual_port = server.server_address[1]
    if args.port == 0:
        print(actual_port, flush=True)
    print(
        terminal.style(
            "Serving {0} on http://127.0.0.1:{1} (Ctrl+C to stop)".format(
                directory, actual_port
            ),
            "green",
            sys.stderr,
        ),
        file=sys.stderr,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def cmd_hash(args):
    algo = args.algo
    kwargs = {}
    if algo == "md5":
        kwargs["usedforsecurity"] = False
    digest = hashlib.new(algo, **kwargs)
    label = "stdin" if args.path == "-" else args.path

    if args.path == "-":
        stream = sys.stdin.buffer
        total = 0
        while True:
            chunk = stream.read(_CHUNK)
            if not chunk:
                break
            total += len(chunk)
            digest.update(chunk)
        if total == 0:
            print("error: empty stdin", file=sys.stderr)
            return 1
    else:
        if os.path.isdir(args.path):
            print("error: {0} is a directory".format(args.path), file=sys.stderr)
            return 1
        try:
            with open(args.path, "rb") as fh:
                while True:
                    chunk = fh.read(_CHUNK)
                    if not chunk:
                        break
                    digest.update(chunk)
        except OSError as exc:
            print("error: {0}: {1}".format(args.path, exc), file=sys.stderr)
            return 1

    print("{0}  {1}  {2}".format(algo, digest.hexdigest(), label))
    return 0


def cmd_json(args):
    path = args.path
    try:
        if path == "-":
            text = sys.stdin.read()
        else:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
    except OSError as exc:
        print("error: {0}: {1}".format(path, exc), file=sys.stderr)
        return 1

    if not text.strip():
        print("error: empty JSON input", file=sys.stderr)
        return 1

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        print("error: invalid JSON: {0}".format(exc), file=sys.stderr)
        return 1

    print(json.dumps(data, indent=2, ensure_ascii=False))
    return 0


def cmd_uuid(args):
    count = args.n
    if count < 1:
        print("error: -n must be a positive integer", file=sys.stderr)
        return 2
    for _ in range(count):
        print(uuid_mod.uuid4())
    return 0


def cmd_ip(args):
    addresses = []
    try:
        hostname = socket.gethostname()
        infos = socket.getaddrinfo(hostname, None, socket.AF_UNSPEC, socket.SOCK_STREAM)
    except socket.gaierror:
        infos = []
    for info in infos:
        addr = info[4][0]
        if addr not in addresses:
            addresses.append(addr)
    if not addresses:
        addresses.append("127.0.0.1")
    for addr in addresses:
        print(addr)
    return 0


def _run_first_line(argv):
    try:
        proc = subprocess.run(argv, capture_output=True, text=True, timeout=10)
    except Exception:
        return "not found"
    if proc.returncode != 0:
        return "not found"
    lines = proc.stdout.strip().splitlines()
    return lines[0] if lines else "unknown"


def cmd_doctor(args):
    print("Python: {0}".format(sys.version.split()[0]))
    node = shutil.which("node")
    git = shutil.which("git")
    python = shutil.which("python") or shutil.which("py")
    print("Node: {0}".format(_run_first_line(["node", "--version"]) if node else "not found"))
    print("Git: {0}".format(_run_first_line(["git", "--version"]) if git else "not found"))
    print("CWD: {0}".format(os.getcwd()))
    print("PATH presence:")
    print("  python: {0}".format(python or "not found"))
    print("  node: {0}".format(node or "not found"))
    print("  git: {0}".format(git or "not found"))
    # Print env var names only (never values) so no secret can leak.
    print("Environment variables (names only):")
    for name in sorted(os.environ):
        print("  {0}".format(name))
    return 0
