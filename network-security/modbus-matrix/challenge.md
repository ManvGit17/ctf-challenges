# The Modbus Matrix

| Category | Flag format |
|---|---|
| Web / Networking | `flag{...}` |

## Description

> An industrial control panel exposes its Modbus interface straight to the network. The status
> lights flicker, and something is watching how fast you react to them.

## What you get

- A Modbus TCP service on `localhost:502` once you run the demo. See [README.md](README.md).
- You'll need to write your own client; a Modbus library or raw sockets both work.

## Hints

The hints are ROT13 encoded so you don't read one by accident. Decode only what you need, in
order. Any ROT13 decoder works, for example [rot13.com](https://rot13.com) or CyberChef.

1. `Gur pbvyf syvc rirel srj frpbaqf, fb jungrire fgngr lbh ernq, lbh unir bayl zbzragf gb npg ba vg.`
2. `Gur tngrxrrcre qbrf abg jnag gur ahzore lbh ernq onpx. Vg jnagf gung ahzore chg guebhtu n ovg bs nevguzrgvp svefg.`
3. `Bayl bapr gur tngrxrrcre vf fngvfsvrq qbrf gur inhyg shegure qbja gur ertvfgre gnoyr bcra hc.`

## Spoilers

- `src/` has the server source.
- `solution/` has the write-up and a reference solver.
