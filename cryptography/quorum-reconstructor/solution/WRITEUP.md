# Quorum Reconstructor: solve path

`src/server.py` runs a toy threshold secret-sharing node. The current epoch's secret is the
constant term of a degree-2 polynomial over a large prime field; any 3 distinct points on that
polynomial are enough to recover it via Lagrange interpolation.

Every new WebSocket connection to `/ws` is issued one share, but `issue_share()` caps itself at
2 shares per epoch, "so a lone player can never reach quorum" talking to the node alone. A
sequential attempt at a 3rd share is refused.

The cap is a textbook check-then-act race:

```python
async def issue_share(epoch):
    if epoch.issued_count >= MAX_SHARES_PER_EPOCH:
        return None
    await asyncio.sleep(ISSUE_DELAY)   # yields the event loop here
    epoch.issued_count += 1
    ...
```

The `await` between the check and the commit hands control back to the event loop. Open several
connections at once, right after an epoch rotates, and every one of them reads the same
pre-increment count and passes the check before any of them commits. A flood of 8 concurrent
connections reliably walks away with more than 2 shares for that epoch.

Collect 3 of those shares, reconstruct the secret with Lagrange interpolation at `x = 0` modulo
the prime the node sends you, and send it back:

```json
{"type": "reconstruct", "epoch_id": <id>, "points": [[x1, y1], [x2, y2], [x3, y3]]}
```

A correct reconstruction gets the node to print its flag. `solution/solve.py` does the whole
thing: it shows the naive sequential attempt failing, then races 8 connections across epochs
until one lands 3 shares in the same epoch.
