# The Port-Knocking Puzzle: write-up

The gateway exposes one port, 8000, with a web UI and two API routes: `/api/knock` and
`/api/admin`. Admin access only opens up after a correct sequence of four "knocks" is sent to
`/api/knock`, each one naming an internal port number.

## Reading the log correctly

`handout/server_status.log` records the sequence as nodes `B, C, D, E`, and lists each node's
bound port:

```
Node B: bound to 8033
Node C: bound to 8021
Node D: bound to 8045
Node E: bound to 8011
Node C: re-bound to 8022
Port 8022 is in use by another process. Node C re-bind failed! Reverting to previous port.
```

A naive parser that just takes the last binding it sees for each node will pick 8022 for node C.
But the very next log line says that re-bind failed and the port reverted. The real sequence is:

```
[8033, 8021, 8045, 8011]
```

Knocking on 8022 instead of 8021 gets you a 5-minute IP ban, not progress.

## Reading the time limit correctly

The log also says the whole sequence has to land inside a 1000ms window. The server tracks each
client's first knock time and resets its progress if more than a second passes before the
sequence completes. `handout/diagnostic_script.py` looks like it automates all of this, but it
calls `time.sleep(0.5)` before every single knock, so a 4-port sequence takes at least 2 seconds:
guaranteed to blow the window and reset every time. It's there to catch anyone who runs it without
reading it first.

## The actual solve

Send the four knocks back to back, with no delay, then immediately request `/api/admin`:

```python
for port in [8033, 8021, 8045, 8011]:
    requests.post(f"{url}/api/knock", json={"port": port})
requests.get(f"{url}/api/admin")
```

Run `solution/solve.py` against the running service to see it end to end. Trying the diagnostic
script's logic as-is, or knocking on 8022, both get you banned instead.
