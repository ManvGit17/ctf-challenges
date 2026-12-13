# TLS Session Hijack

| Category | Flag format |
|---|---|
| Network / Cryptography | `flag{...}` |

## Description

> A stateless resumption service hands out signed session tickets so clients can skip the full handshake. Its status page says a little too much about how those tickets are minted.

## What you get

- A TCP service on `localhost:8080` once you run the demo. See [README.md](README.md).
- `src/server.py`, the ticket server source (the flag itself lives inside the container at `/flag.txt`).

## Hints

The hints are ROT13 encoded so you don't read one by accident. Decode only what you need, in
order. Any ROT13 decoder works, for example [rot13.com](https://rot13.com) or CyberChef.

1. `Gur fgnghf raqcbvag vf zrnag sbe qvntabfgvpf, abg fgenatref.`
2. `Gvpxrgf ybbx bcndhr va Onfr64, ohg gurve olgrf sbyybj n fgnaqneq gnt-yratgu-inyhr sbezng.`
3. `Syvccvat n svryq vafvqr gur gvpxrg vf abg rabhtu vs gur freire fgvyy purpxf jub fgnegrq gur frffvba.`
4. `Nfx sbe n erny gvpxrg svefg, xrrc vgf frffvba vqragvsvre, er-fvta gur ryringrq svryqf jvgu gur yrnxrq frperg, naq erfhzr.`

## Spoilers

- `solution/` has the write-up and a reference solver.
