# DevKit v1 — Specification

## Goal
A small, genuinely useful `devkit` CLI in stdlib-only Python (3.11-compatible syntax,
run on 3.15). Every documented command runs and is proven by test output.

## Non-goals
- No third-party dependencies; no `pip install` / build isolation; no setuptools at runtime.
- No network beyond the loopback `serve` listener and the `git` remote.
- No elevation, no system mutation (no registry/PATH/env/services/firewall/hosts edits).
- No Windows-tree or process-tree kills; `killport` kills exactly one PID or nothing.

## Command surface (8 subcommands)

### 1. `ports`
List TCP listeners on this machine: `PORT  PID  IMAGE` (image is the owning process's
executable path, or `?` when it cannot be resolved). Uses the numeric listener state from
`ctypes` `GetExtendedTcpTable` (or structural `netstat` parsing if unavailable); never
matches localized words such as "LISTENING".

### 2. `killport PORT [--yes]`
Resolve the PID listening on `PORT`; print the target (port, PID, image).
- Without `--yes`: print what would happen, exit 0, kill nothing.
- With `--yes`: terminate that single PID (no `/T`, no tree).
- Refuse (exit 1 with a reason) when the PID is 0 or 4, the own process, the parent
  process, the image path is under `C:\Windows`, or the image path is unresolvable.

### 3. `serve [DIR] [--port N]`
Static HTTP server bound to `127.0.0.1` only; default directory is cwd.
`ThreadingHTTPServer` subclass with `allow_reuse_address = False` and
`allow_reuse_port = False` (never `SO_REUSEADDR`). Optionally set `SO_EXCLUSIVEADDRUSE`
inside `server_bind` before `super()`; never after `SO_REUSEADDR` (WSAEINVAL).
`--port 0` prints the chosen port. `Ctrl+C` exits 0.

### 4. `hash PATH|- [--algo sha256|md5]`
Stream input in chunks; md5 uses `usedforsecurity=False`. Print `algo  digest  path|stdin`.
Empty stdin or a directory → error, exit 1.

### 5. `json [PATH|-]`
Validate and pretty-print JSON. Invalid or empty input → stderr, exit 1.

### 6. `uuid [-n N]`
Print one UUID per line. `N < 1` → usage error, exit 2.

### 7. `ip`
Print local addresses only (no outbound connection) via
`getaddrinfo(gethostname())` or `GetAdaptersAddresses`.

### 8. `doctor`
Print Python/Node/git versions, cwd, and PATH presence. Print env var names only;
redact values matching `KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL`. Exit 0.

## Cross-cutting behavior
- argparse subcommands; `--help` on the top-level and every subcommand; `--version`
  prints `devkit 0.1.0`.
- Exit codes: 0 = success, 1 = runtime/user failure, 2 = usage error.
- No tracebacks for user mistakes; readable messages instead.
- Data on stdout, errors on stderr.
- Paths with spaces, unicode, and relative paths work.
- Color only when stdout is a TTY and `NO_COLOR` is unset.
- `--help` / `--version` output is ASCII.

## Safety behavior
- Never mutate the system; never kill a PID outside the rules above.
- `killport` fails closed on unknown image path; re-checks PID/port immediately before
  killing; documents the PID-reuse race; never tree-kills.
- `serve` binds loopback, serves only the chosen directory, no traversal escape.

## Exit codes
- `0` success (including `killport` dry run, `serve` on Ctrl+C).
- `1` runtime/user failure (missing path, invalid JSON, refused kill, bind failure, etc.).
- `2` usage error (unknown flag, missing required arg, invalid `-n`, bad subcommand).

## Acceptance criteria (per command)
- `ports`: prints at least the header row; every non-empty line is `PORT PID IMAGE`
  with integer PORT and PID and a non-empty IMAGE (`?` allowed); succeeds with exit 0
  even when no listeners exist.
- `killport`: dry run prints target and exits 0 without killing; `--yes` terminates only
  the target PID and exits 0; each refusal rule exits 1 with a reason.
- `serve`: serves the chosen directory over loopback; occupied-port bind fails with exit 1;
  `--port 0` reports the real port; Ctrl+C exits 0.
- `hash`: correct digest for sha256/md5 on files and stdin; `algo  digest  path|stdin`
  output shape; empty stdin and directories error with exit 1.
- `json`: pretty-prints valid JSON; invalid/empty errors to stderr with exit 1.
- `uuid`: `-n N` prints N UUIDs; `-n 0` exits 2.
- `ip`: prints one or more address strings; no outbound connection; exit 0.
- `doctor`: prints the required sections; env values matching the secret pattern are
  redacted (names only); exit 0.
