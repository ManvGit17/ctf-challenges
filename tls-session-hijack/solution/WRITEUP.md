# TLS Session Hijack: intended solve path

The server mimics TLS session ticket resumption over raw TCP. Tickets are ASN.1 DER
sequences authenticated with HMAC-SHA256, and the server checks whether the ticket's
`session_id` belongs to a session it previously issued.

## 1. Leak the signing seed

The `STATUS` command returns server uptime alongside the raw `Session Seed`:

```
=== Server Status ===
Start time: ...
Uptime: ... seconds
Session Seed: <32 hex chars>
```

From `src/server.py`, the ticket HMAC key is derived directly from that seed:

```python
key = hashlib.sha256(seed.encode() + b":ticket_v1").digest()
```

## 2. Register a valid session

The `RESUME` handler rejects any `session_id` that is not in `active_sessions`. Sending
`LOGIN player` creates an active session and returns a Base64-encoded ticket with
`is_admin = False`.

## 3. Parse and forge the DER ticket

Base64-decoding the ticket yields a DER `SEQUENCE` (`0x30`) containing six fields:

1. `version` (`INTEGER`, `0x02`)
2. `timestamp` (`INTEGER`, `0x02`)
3. `username` (`UTF8String`, `0x0C`)
4. `session_id` (`OCTET STRING`, `0x04`)
5. `is_admin` (`BOOLEAN`, `0x01`)
6. `mac` (`OCTET STRING`, `0x04`)

Keep `version`, `timestamp`, `username`, and `session_id` from the issued ticket, set
`is_admin` to `0xFF` (`True`), recompute the HMAC-SHA256 over the first five DER-encoded
fields with the derived key, and re-wrap all six items in a DER `SEQUENCE`.

## 4. Resume as admin

Send `RESUME <forged_b64>`. The server verifies the timestamp, MAC, active `session_id`,
and `is_admin` flag, then returns:

```
FLAG:flag{tls_s3ss10n_r3sumpt10n_h1j4ck_teardr0p}
```

## Why shortcuts fail

- Forging a ticket with a random `session_id` without calling `LOGIN` fails with
  `DENIED: Unrecognized session`.
- Flipping the `is_admin` byte inside a real ticket without recomputing the HMAC fails
  with `DENIED: Invalid or expired ticket`.
- Resuming an unmodified `LOGIN` ticket returns `DENIED: Admin access required`.

## Reference solver

```bash
python solve.py 127.0.0.1 8080
```
