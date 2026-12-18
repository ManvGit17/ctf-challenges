# The Modbus Matrix: write-up

The service speaks plain Modbus TCP. Three function codes matter: read coils (1), write a
single register (6), and read holding registers (3).

## The coils are a moving target

A background thread randomizes 8 coils every 5 seconds. Reading them with function code 1,
start address 0, quantity 8, returns their current state packed into one byte, and the server
remembers both that value and the timestamp of the read.

## The authorization check

Writing to holding register 50 (function code 6) is checked against what was last read:

```python
expected_val = (last_read_value * 1337) % 65536
```

The write only counts if it lands within 3 seconds of the read and the value matches exactly.
Read the coils, compute the expected value immediately, and write it before the window closes.

## Getting the flag out

Once authorized, holding registers starting at 100 (function code 3) stop returning zeros and
return the flag instead, two ASCII bytes packed per 16-bit register.

## Full sequence

1. Read coils 0-7 (FC 1) to get the current status byte.
2. Multiply it by 1337, mod 65536, and write that value to register 50 (FC 6) right away.
3. Read 15 holding registers starting at address 100 (FC 3) and unpack two bytes per register
   into ASCII.

Reading the registers before authorizing, or waiting too long between steps 1 and 2, both just
get you zeros. Run `solution/solve.py` against the running service to see the full exchange.
