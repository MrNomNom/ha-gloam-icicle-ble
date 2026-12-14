"""Self-check: builders reproduce the exact bytes the lights accepted on 2026-12-14."""
import importlib.util, pathlib
s = importlib.util.spec_from_file_location("p", pathlib.Path(__file__).parents[1] / "custom_components/xmas_dual_ble/protocol.py"); p = importlib.util.module_from_spec(s); s.loader.exec_module(p)
h = lambda b: b.hex(" ")
assert h(p.frame(p.static(0, 100), 2, 0x0B)) == "00 02 80 00 00 0d 0e 0b 3b b1 00 00 00 00 64 00 00 1e 00 00 6e"
assert h(p.frame(p.static(100, 100), 3, 0x0B)) == "00 03 80 00 00 0d 0e 0b 3b b1 00 00 00 64 64 00 00 1e 00 00 d2"
assert h(p.frame(p.effect(1, 50, 20), 7, 0x0B)) == "00 07 80 00 00 06 07 0b e0 02 00 01 32 14"
assert h(p.frame(p.power(False), 1, 0x0A)) == "00 01 80 00 00 02 03 0a 71 24"
assert p.parse_state(bytes.fromhex("8023700c0b6464")) == {"on": True, "effect": "C1/C2 Slow Crossfade", "speed": 11}
assert p.parse_state(bytes.fromhex("8024610250")) == {"on": False, "effect": None}
assert sorted(p.EFFECTS.values()) == list(range(1, 17))
print("protocol OK")
