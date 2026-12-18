# USB Phantom: solve path

`usb_phantom.pcap` is a raw USB capture. Filter on Interrupt IN transfers to get the HID
reports:

```
tshark -r usb_phantom.pcap -Y "usb.transfer_type == 0x01 && usb.data_len == 8" -T fields -e usb.capdata
```

Each 8-byte report is `[modifier][reserved][keycode][...]`. Translating keycodes to ASCII one
at a time gives a long run of near-readable text with garbage mixed in: that's typos.

The typist backspaces every mistake. Treat the stream as a tiny state machine instead of a
straight translation:

- modifier bit `0x02` (left Shift) means read the keycode from the shifted table,
- keycode `0x2a` (Backspace) means drop the last character already in the buffer,
- anything else appends to the buffer.

Replaying the whole capture that way removes every typo and leaves the real message, which
contains `flag{u5b_h1d_p4rs3r}` partway through. `solution/solve.py` does this end to end.
