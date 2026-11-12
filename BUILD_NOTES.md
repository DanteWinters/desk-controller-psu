# DeskController v1 – build notes

Board: 160 × 110 mm, 2-layer, all through-hole. **Every connection is on the bottom copper.**
The top is a ground pour with isolation rings around the holes (less laser time). It is optional: the board works even if you never solder on top.

## Laser files (`fab/`)
| File | Use |
|---|---|
| `laser_BOTTOM_B.Cu_mirrored.svg` | Bottom copper, already mirrored for engraving from the bottom side. Black = copper to keep. Holes are drawn at their real size, so they double as drill centre marks. |
| `laser_TOP_F.Cu.svg` | Top ground pour (optional). The area under the PSU and AC cord is fully cleared. |
| `gerber/` | Gerbers + Excellon drill file + drill map, in case you ever order the board instead. |

Rules used: trace ≥ 0.6 mm (12 V = 2.5 mm, 5 V = 1.5 mm), clearance ≥ 0.4 mm.
The barrel-jack and USB-A shell pads are slots. Drill them round (≈1.5 mm and 2.3 mm) or drill two holes and file between them.

## BOM
| Ref | Part |
|---|---|
| J1, J8–J10 | 2-pin PCB screw terminal, 5.08 mm (Phoenix MKDS 1,5 style) |
| J2–J4 | DC barrel jack 5.5 × 2.1 mm, PCB horizontal |
| J5–J7 | USB-A female, THT right-angle (Molex 67643 footprint – common cheap ones fit) |
| J11 | 1×15 male header 2.54 mm · J12 1×2 male header |
| U1 | ESP32 DevKit V1 **30-pin**, on 2× 1×15 female headers, rows 25.4 mm apart |
| U2 | 12→5 V buck module, connected to the 4 pads with short wires (any module) |
| U3–U5 | PC817 optocoupler (DIP-4) |
| C1 | 470 µF 25 V (Ø10, 5 mm pitch) · C2 470 µF 10–16 V (Ø8, 3.5 mm pitch) |
| R1 2k2, R2 1k, R3–R5 220 Ω | ¼ W axial |
| D1, D2 | 3 mm LEDs |
| PS1 | WX-DC2405 on 4× M3 standoffs (≥10 mm), plus 2× M3 holes (H1, H2) for mounting the board |

## Wiring
- **AC:** kettle-cord inlet → straight to the module's AC terminal. Tie the cord down through the ZT1/ZT2 slots. No mains copper on this board. Use an inlet with a fuse holder (or an inline fuse), and earth any metal.
- **Module DC+/DC−** → J1 (+ top, − bottom).
- **J8–J10** → each switch's push button. **C** = the button leg that sits high (measure with a meter: the leg showing ~3.3–5 V); **E** = the leg on the switch's GND. Remove the old transistors.
- **J5–J7** → USB-A to micro-USB cables to the 2 HDMI switches + USB switch.

## ESPHome (switch toggles)
```yaml
output:
  - {platform: gpio, pin: GPIO25, id: sw1_out}
  - {platform: gpio, pin: GPIO26, id: sw2_out}
  - {platform: gpio, pin: GPIO27, id: sw3_out}
button:
  - platform: output
    name: "HDMI switch 1"
    output: sw1_out
    duration: 150ms
  # repeat for sw2_out / sw3_out
```

## Future touchscreen (J11 / J12)
J11 mirrors the ESP32's right-hand pin row: SPI `18 SCK · 23 MOSI · 19 MISO · 5 CS`, I²C `21 SDA · 22 SCL`, spare `4 · 16 · 17 · 2 · 15`, plus GND and 3V3. J12 = 5 V + GND for the display's power.
