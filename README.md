# DeskController

A single PCB that tidies up the electronics in my desk stand. It distributes 12 V and 5 V power and lets an ESP32 (through Home Assistant) press the buttons on two HDMI switches and a USB switch.

![Top render](fab/render_top.png)

**Status:** v1 design, not yet built or tested in hardware. ERC and DRC are clean in KiCad 10.

## What's on the board
| Block | Details |
|---|---|
| **AC → 12 V** | WX-DC2405 open-frame module (PS1) on 4× M3 standoffs over the left half. The kettle-cord (IEC) inlet is wired **directly** to the module's AC terminal and tied down through the ZT1/ZT2 slots. **No mains voltage on PCB copper.** |
| **12 V out** | J1 screw terminal in (from the module's DC out), 470 µF bulk cap, power LED, 3× 5.5/2.1 mm barrel jacks: USB hub, USB charger, spare. |
| **5 V** | Any 12→5 V buck module (U2) connected with wire legs, 470 µF bulk cap, power LED, 3× USB-A sockets that power the 2 HDMI switches + the USB switch (via USB-A → micro-USB cables). Also feeds the ESP32 VIN. |
| **ESP32** | DevKit V1 30-pin (2×15, 25.4 mm row spacing) on female headers; antenna over a copper keep-out at the board edge. |
| **Switch control** | GPIO25/26/27 → 220 Ω → PC817 optocoupler → 2-pin screw terminal wired across each switch's push button. These GPIOs stay quiet during boot, so the switches don't toggle on ESP32 reset. |
| **Expansion** | J11 (1×15) mirrors the ESP32's right-hand pin row for a future touchscreen: SPI `18 SCK · 23 MOSI · 19 MISO · 5 CS`, I²C `21 SDA · 22 SCL`, spare `4 · 16 · 17 · 2 · 15`, GND, 3V3. J12 = 5 V + GND for display power. |

## Repository layout
| Path | Contents |
|---|---|
| `DeskController.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 10 project, schematic, board |
| `DeskController.kicad_sym`, `DeskController.pretty/` | Project-local symbols (ESP32 DevKit, buck module) and footprints (ESP32 socket, buck pads, PSU outline, zip-tie slots) |
| `sym-lib-table`, `fp-lib-table` | Point KiCad at the project-local libraries (`${KIPRJMOD}`) |
| `fab/` | Generated outputs: schematic PDF, top render, laser SVGs, Gerbers + drill |

Open `DeskController.kicad_pro` in **KiCad 10** or later. All other footprints come from the standard KiCad libraries.

## Manufacturing (home laser-etched, 2-layer)
Board: 160 × 110 mm, all through-hole.

- **Every connection is on the bottom copper (B.Cu).** The top (F.Cu) is an optional ground pour with only isolation rings around holes, and it is cleared under the PSU and AC cord. The board works without any top-side soldering.
- Design rules: tracks ≥ 0.6 mm (12 V = 2.5 mm, 5 V = 1.5 mm), clearance ≥ 0.4 mm.
- `fab/laser_BOTTOM_B.Cu_mirrored.svg`: bottom copper, mirrored for engraving from the bottom side. Black = copper to keep. Holes are drawn at their real size, so they double as drill centre marks.
- `fab/laser_TOP_F.Cu.svg`: optional top ground pour.
- `fab/gerber/`: Gerbers + Excellon drill + drill map, for ordering from a fab instead.
- Barrel-jack and USB-A shell pads are slots: drill round and oversized, or drill two holes and file between them.

## Bill of materials
| Ref | Part |
|---|---|
| J1, J8–J10 | 2-pin PCB screw terminal, 5.08 mm (Phoenix MKDS 1,5 style) |
| J2–J4 | DC barrel jack 5.5 × 2.1 mm, PCB horizontal |
| J5–J7 | USB-A female, THT right-angle (Molex 67643 footprint) |
| J11 / J12 | 1×15 / 1×2 male header, 2.54 mm |
| U1 | ESP32-WROOM-32 DevKit V1, 30-pin, on 2× 1×15 female headers |
| U2 | 12 → 5 V buck module (LM2596 / MP1584 style) |
| U3–U5 | PC817 optocoupler, DIP-4 |
| C1 | 470 µF 25 V electrolytic, Ø10 mm, 5 mm pitch |
| C2 | 470 µF 10–16 V electrolytic, Ø8 mm, 3.5 mm pitch |
| R1 / R2 / R3–R5 | 2.2 kΩ / 1 kΩ / 220 Ω, ¼ W axial |
| D1, D2 | 3 mm LED |
| PS1 | WX-DC2405 AC-DC module + 4× M3 standoffs (≥ 10 mm) |
| H1, H2 | M3 holes for mounting the board in the stand |

## Wiring
- **AC:** IEC inlet (preferably fused) → module AC terminal. Strain-relieve the cord with zip ties through ZT1/ZT2.
- **Module DC+ / DC−** → J1 (`+` top, `−` bottom).
- **J8–J10 (SW1–SW3)** → across each switch's push button. **C** = the button leg that sits high (measure ~3.3–5 V), **E** = the leg on the switch's GND. The optocoupler shorts the button while the GPIO is high.
- **J5–J7** → USB-A to micro-USB cables to the switches.

## Firmware (ESPHome example)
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

## Open items / review requests
- Confirm the ESP32 board is the 30-pin (2×15) variant before etching. Only the U1 socket footprint would change if it isn't.
- Check the barrel-jack and USB-A footprints against the actual parts bought.
- Fusing: currently relies on the PSU module's internal fuse plus a fused IEC inlet.
