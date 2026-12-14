# Dual-colour Christmas lights (BLE) for Home Assistant

Local Bluetooth control of the two-channel "C1 / C2" Christmas light strings that
show up as `IOTBT…` (product ID `0x49`, sold with the Surplife app).

Each string gets:

- a **light** with on/off, brightness and the 16 built-in modes as effects
- a **button for each mode** (C1 Steady on, C2 Breath, …) on the device page
- **Speed Slow / Normal / Fast** buttons for the effect speed

Home Assistant connects only to send a command and lets go after 30 s, so the vendor
app can still connect. State changes made elsewhere are read from the light's
Bluetooth advertisements, with no connection needed.

## Install

HACS → ⋮ → Custom repositories → add this repository's URL as an *Integration*, install
it, restart Home Assistant, then add the lights from the discovery notification or
Settings → Devices & services → Add integration.

Remove the lights from any other integration first (for example LEDnetWF BLE): the
light takes only one Bluetooth connection at a time.

## Protocol

Commands go to characteristic `ff01` inside an 8-byte frame
`00 <seq> 80 00 <len:2> <len+1> <0a|0b>` (`0a` = reply wanted).

| Function | Payload |
|---|---|
| Power | `71 23` on, `71 24` off (the light drops the BLE link after off) |
| Steady light | `3b b1 00 00 00 <mix 0-100> <brightness 0-100> 00 00 1e 00 00 <sum>` — mix 0 = C1 only, 100 = C2 only |
| Mode | `e0 02 00 <mode 1-16> <speed 0-100> <brightness 0-100>` |
| State query | `ea 81 8a 8b` → `ea 81 01 00 49 09 <23 on> <70 mode / 61 steady> <mode> <speed> …` |

Manufacturer data `0x5A00` in the advertisement carries the same state:
`80 <power> <70|61> <mode> <speed> …`. Brightness and the mix are not reported.
Mode numbers above 16 start nothing (the light keeps its current output); 0 becomes 3.

| # | Mode | # | Mode |
|---|---|---|---|
| 1 | C1 Steady on | 9 | C1/C2 Crossfade |
| 2 | C2 Steady on | 10 | C1 Fast Twinkle |
| 3 | Mix (C1&C2 Steady on), power-on default | 11 | C1/C2 Alternate Flash |
| 4 | C1 Breath | 12 | C1/C2 Slow Crossfade |
| 5 | C2 Breath | 13 | C1 Flash |
| 6 | C1 Twinkle | 14 | C2 Flash |
| 7 | C2 Twinkle | 15 | C1 Flash 2 |
| 8 | C1&C2 Breath | 16 | C1/C2 Crossfade 2 |

Names 1–8 follow the vendor app; 9–16 describe what the modes do. The app's "Auto"
is not a mode of the light.

How it was found: commands written from a laptop with `bleak`, checked against the
light's `ea 81` state reply, and each mode filmed with a camera and measured per bulb set.

## Test

`python3 tests/test_protocol.py` checks the command builders against the bytes the lights accepted.
