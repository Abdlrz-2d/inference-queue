# Inference Queue

Coordinate multiple Python workers with durable SQLite leases and replay-safe task IDs.

## Quick start

Use Python 3.12 from the repository root. The offline demo uses the standard library.

```sh
python app.py
python -m unittest -v
```

Additional example (see prerequisites below):

```sh
python app.py --workers 4
```

## How it works

A single UPDATE RETURNING claims one task. A new owner can reclaim after 30 seconds. Completion checks the owner token. Up to three attempts are allowed. Use SQLite 3.35+ on local disk.

See [app.py](app.py) for `claim` and [test_app.py](test_app.py) for the 3 tests.

## Reference run

A fresh queue processes 100 synthetic inputs. Repeating the command adds zero results.

## Scope

Single-host demo with a fixed sigmoid scorer. Computation can repeat after a crash. Restart workers to reclaim expired tasks. Exhausted tasks need review. SQLite serializes writes.
