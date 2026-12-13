# WebSocket Masking Mismatch

| Category | Flag format |
|---|---|
| Web / Networking | `flag{...}` |

## Description

> A gateway inspects every WebSocket message before handing it off to a lightweight backend parser. Both claim to follow the same framing rules, but only up to a point.

## What you get

- A WebSocket service on `ws://localhost:8000` once you run the demo. See [README.md](README.md).
- `src/server.py`, the gateway and backend source (the flag itself lives inside the container at `/flag.txt`).

## Hints

The hints are ROT13 encoded so you don't read one by accident. Decode only what you need, in
order. Any ROT13 decoder works, for example [rot13.com](https://rot13.com) or CyberChef.

1. `Gur tngrjnl purpxf lbhe zrffntr orsber sbejneqvat vg, fb fraqvat cynva pbzznaqf trgf pnhtug.`
2. `Fubeg senzrf naq rkgraqrq senzrf ner fhccbfrq gb haznfx gur fnzr jnl. Guvf cnefre qvfnterrf.`
3. `Bapr n cnlybnq pebffrf 125 olgrf, gur onpxraq ernqf gur sbhe-olgr znfx bar fgrc bhg bs cunfr.`
4. `Cnq lbhe WFBA cnfg gur guerfubyq naq cer-znfx vg sbe gur ohttl ybbc fb gur tngrjnl frrf abvfr.`

## Spoilers

- `solution/` has the write-up and a reference solver.
