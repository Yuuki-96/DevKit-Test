# DevKit

A small, dependency-free developer toolbox: one `devkit` command with eight
subcommands, written entirely with the Python standard library (3.11+).

## Requirements

- Python 3.11 or newer (developed and tested on 3.15).
- Windows for `ports`/`killport` process introspection (uses the native
  `GetExtendedTcpTable` API). Other commands are cross-platform.
- No third-party packages and no installation required.

## Run without installing

From the repository root:

```
python -m devkit --help
python -m devkit <command> ...
```

If installed (`pip install .`), the `devkit` console script is available too.

## Commands

| Command | Description |
| --- | --- |
| `ports` | List TCP listeners as `PORT  PID  IMAGE`. |
| `killport PORT [--yes]` | Resolve the process listening on `PORT`; terminate it only with `--yes`. |
| `serve [DIR] [--port N]` | Serve `DIR` (default: current directory) over loopback HTTP on `127.0.0.1`. |
| `hash PATH\|- [--algo sha256\|md5]` | Stream a checksum of a file or stdin. |
| `json [PATH\|-]` | Validate and pretty-print JSON. |
| `uuid [-n N]` | Print N UUIDs, one per line. |
| `ip` | Print local IP addresses (no outbound connection). |
| `doctor` | Print Python/Node/git versions, cwd, PATH presence, and env var names. |

Exit codes: `0` success (including a `killport` dry run and `serve` on Ctrl+C),
`1` runtime/user failure, `2` usage error.

## Examples

```
$ python -m devkit ports
PORT  PID  IMAGE
8080  4211  C:\Program Files\Python315\python.exe

$ python -m devkit killport 8080
Would terminate PID 4211 (C:\Program Files\Python315\python.exe) on port 8080

$ python -m devkit serve . --port 0
54321
Serving C:\repo on http://127.0.0.1:54321 (Ctrl+C to stop)

$ python -m devkit hash README.md
sha256  7d865e959b2466918c9863afca942d0fb89d7c9ac0c99bafc3749504ded97730  README.md

$ python -m devkit hash - --algo md5
hello
md5  5d41402abc4b2a76b9719d911017c592  stdin

$ python -m devkit json
{"a": [1, 2, 3], "b": true}
{
  "a": [
    1,
    2,
    3
  ],
  "b": true
}

$ python -m devkit uuid -n 3
9f3f8c28-1d6b-4b9c-8c7a-6a7b2f1e5d3a
f2a1b3c4-0d1e-4f2a-8b9c-7d6e5f4a3b2c
1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d

$ python -m devkit ip
192.168.1.23

$ python -m devkit doctor
Python: 3.15.1
Node: v26.2.0
Git: git version 2.53.0
CWD: C:\repo
PATH presence:
  python: C:\Program Files\Python315\python.exe
  node: C:\Program Files\nodejs\node.exe
  git: C:\Program Files\Git\cmd\git.exe
Environment variables (names only):
  ...
```

## Safety notes

- `killport` defaults to a dry run: it prints what it would do and kills
  nothing. `--yes` terminates exactly one PID (no process tree). It refuses PID
  0/4, its own PID, its parent PID, any image path under `C:\Windows`, and any
  PID whose image path cannot be resolved. It re-checks the port/PID immediately
  before terminating, but there is still an unavoidable PID-reuse race: the
  listener could exit and the PID be reassigned in the small window between the
  check and the terminate call.
- `serve` binds `127.0.0.1` only, never sets `SO_REUSEADDR`, and requests an
  exclusive bind so it fails (exit 1) on an already-occupied port. It serves only
  the chosen directory; `..` path components are rejected, so there is no
  directory traversal escape.

## License

MIT. See [LICENSE](LICENSE).
