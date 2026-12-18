# Quorum Reconstructor

| Category | Flag format |
|---|---|
| Cryptography | `flag{...}` |

## Description

> A node holds one share of this epoch's secret, and swears that's all it will ever hand out
> to any one visitor. It has never had to defend that promise against more than one visitor at
> once.

## What you get

- A web dashboard and WebSocket endpoint on `http://localhost:5000` once you run the demo. See
  [README.md](README.md).

## Hints

The hints are ROT13 encoded so you don't read one by accident. Decode only what you need, in
order. Any ROT13 decoder works, for example [rot13.com](https://rot13.com) or CyberChef.

1. `Bar ng n gvzr vf n cebzvfr. Nyy ng bapr vf n dhrfgvba.`
2. `Orgjrra gur punaprq ybbx naq gur jevggra ahzore, fbzrguvat ryfr pna unccra.`
3. `Gur fraq-znal pbafbyr urycre vf nyernql ba gur cntr, vs lbh'q enyure abg jevgr lbhe bja.`
4. `Guerr ibvprf nterrvat ba gur fnzr rcbpu vf nyy vg gnxrf.`

## Spoilers

- `src/` has the service source.
- `solution/` has the write-up and solver.
