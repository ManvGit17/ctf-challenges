# The Port-Knocking Puzzle

| Category | Flag format |
|---|---|
| Web / Networking | `flag{...}` |

## Description

> The Nexus Gateway only answers on one port. Everything else it guards is behind a sequence
> only the firewall's own deployment log ever wrote down.

## What you get

- A web UI and REST API on `http://localhost:8000` once you run the demo. See
  [README.md](README.md).
- `files/server_status.log`: a boot log from the gateway's deployment.
- `files/diagnostic_script.py`: a script left behind by whoever set this up.

## Hints

The hints are ROT13 encoded so you don't read one by accident. Decode only what you need, in
order. Any ROT13 decoder works, for example [rot13.com](https://rot13.com) or CyberChef.

1. `Gur tngrjnl bayl fubjf bar cbeg, ohg vg vf pbhagvat n frdhrapr bs xabpxf ba bguref oruvaq vg.`
2. `N ybt gung zragvbaf n punatr vf abg svavfurq hagvy lbh ernq jung unccrarq evtug nsgre gur punatr.`
3. `Gur sverjnyy sbetrgf lbhe cebterff vs lbh gnxr lbhe gvzr orgjrra xabpxf.`
4. `N fpevcg zrnag gb uryc lbh cebor guvf flfgrz jnf arire zrnag gb or snfg rabhtu gb fhpprrq.`

## Spoilers

- `src/` has the server source.
- `solution/` has the write-up and a reference solver.
