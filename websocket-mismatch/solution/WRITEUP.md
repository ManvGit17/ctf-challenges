# WebSocket Masking Mismatch: write-up

The service runs a single process that plays two roles for every connection: a gateway that
checks each frame before "forwarding" it, and a backend that actually acts on it. Both sit in
the same request handler, one after the other.

## The gateway's check

After the handshake, the gateway unmasks each frame the standard way:

```python
gateway_payload[i] = masked_payload[i] ^ mask_key[i % 4]
```

If the unmasked bytes contain `admin` or `flag`, the connection is closed with "Blocked by WAF".
So a frame that spells out `{"action":"admin"}` directly gets rejected before it ever reaches
the interesting code.

## The backend's bug

The backend unmasks the same bytes again, supposedly the same way, but only for frames up to
125 bytes. Once the payload needs the extended 2-byte length field (anything over 125 bytes), the
loop shifts by one:

```python
if payload_len > 125:
    backend_payload[i] = masked_payload[i] ^ mask_key[(i + 1) % 4]
else:
    backend_payload[i] = masked_payload[i] ^ mask_key[i % 4]
```

That one-index offset means a payload masked with `mask[(i+1) % 4]` decodes to garbage under the
gateway's `mask[i % 4]` pass, but decodes correctly under the backend's shifted pass.

## Putting it together

1. Build the real request: `{"action":"admin","padding":"AAAA...."}`, padded past 125 bytes so
   the frame needs the extended length field and trips the backend's bug.
2. Pick a 4-byte mask where no two adjacent bytes are equal, for example `11 22 33 44`.
3. Mask the payload with `mask[(i + 1) % 4]` instead of the normal `mask[i % 4]`.
4. Send it as a standard masked WebSocket text frame (opcode `0x1`, mask bit set, 126 length
   marker, 2-byte extended length).

The gateway unmasks with `mask[i % 4]`, gets scrambled bytes, finds no `admin` or `flag`
substring, and lets the frame through. The backend unmasks the same bytes with
`mask[(i + 1) % 4]` (same bug that let us pick the mask in the first place), recovers the exact
JSON we meant, sees `"action": "admin"`, and replies with the flag.

A naive client that just sends the admin JSON straight, masked the normal way, gets caught by
the gateway's filter every time: that's the negative control.

Run `solution/solve.py` against the running service to see it end to end.
