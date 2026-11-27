# DeskController

A single PCB that tidies up the electronics in my desk stand. It distributes 12 V and 5 V power and lets an ESP32 (through Home Assistant) press the buttons on two HDMI switches and a USB switch. It also has four general-purpose button inputs to use until a touchscreen is added.

| Top | Bottom (SMD side) |
|---|---|
| ![Top render](fab/render_top.png) | ![Bottom render](fab/render_bottom.png) |

**Status:** v2.1 design, not yet built or tested in hardware. ERC and DRC are clean in KiCad 10, with zero unconnected items even when only the bottom copper is counted.

### Changes in v2.1
- The four button jumpers (JP1–JP4) are now **3-pad solder jumpers** on the bottom instead of pin headers. To choose GND or 3V3, bridge the middle pad to one side with a blob of solder.

### Changes in v2
- Spare barrel jack removed. Now there are **2 barrel jacks** (USB hub, USB charger) plus **2 screw terminals** (J4, J5) for wiring 12 V directly.
- Buck converter is the **LM2596S ZX-001** module (43 × 21 mm, pads 39.5 × 17.78 mm). Its output is set to 5.0 V before it goes on the board.
- **All resistors, capacitors, LEDs and optocouplers are SMD**, on the bottom (solder) side.
- **4 configurable button GPIOs** with a jumper per button to choose GND or 3V3 (see below).
- Switch outputs moved to **IO32 / IO33 / IO25** on one 6-way screw terminal (J9).

## What's on the board
| Block | Details |
|---|---|
| **AC → 12 V** | WX-DC2405 open-frame module (PS1) on 4× M3 standoffs over the left half. The kettle-cord (IEC) inlet is wired **directly** to the module's AC terminal and tied down through the ZT1/ZT2 slots. **No mains voltage on PCB copper.** |
| **12 V** | J1 screw terminal in (from the module's DC out), 470 µF bulk cap, power LED. Outputs: J2 barrel jack (USB hub), J3 barrel jack (USB charger), J4 + J5 screw terminals. |
| **5 V** | LM2596S ZX-001 module (U2), 470 µF bulk cap, power LED, 3× USB-A sockets for the 2 HDMI switches + the USB switch (via USB-A → micro-USB cables). Also feeds the ESP32 VIN. |
| **ESP32** | DevKit V1 30-pin (2×15, 25.4 mm row spacing) on female headers. The antenna sits over a copper keep-out. |
| **Switch control** | IO32 / IO33 / IO25 → 220 Ω → PC817 optocoupler → J9 (6-way terminal: C and E for SW1, SW2, SW3), wired across each switch's push button. These GPIOs stay quiet during boot, so the switches don't toggle when the ESP32 resets. |
| **Buttons** | 4 blocks: button header J12–J15 and solder jumper JP1–JP4 (see below). |
| **Expansion** | J10 (1×15) mirrors the ESP32's right-hand pin row for a future touchscreen: SPI `18 SCK · 23 MOSI · 19 MISO · 5 CS`, I²C `21 SDA · 22 SCL`, spare `4 · 16 · 17 · 2 · 15`, GND, 3V3. J11 = 5 V + GND for display power. |

## Button GPIOs (J12–J15 + JP1–JP4)
```
ESP GPIO ──330Ω── IO ┤button├ COM        JPn (solder jumper, bottom side):  [3V3] [C] [G]
                                          bridge C–G   : press = LOW   → use internal pull-UP
                                          bridge C–3V3 : press = HIGH  → use internal pull-DOWN
```
| Block | GPIO |
|---|---|
| BTN1 (J12 / JP1) | IO26 |
| BTN2 (J13 / JP2) | IO27 |
| BTN3 (J14 / JP3) | IO14 (pulses briefly at boot; harmless for a button) |
| BTN4 (J15 / JP4) | IO13 |

JP1–JP4 use KiCad's standard `SolderJumper_3_Open` symbol with a project footprint (`SolderJumper-3_Open_Pad1.5x2.0mm_Gap0.5mm`). KiCad's stock solder-jumper footprints have ~0.25 mm gaps, too fine for laser etching; 0.5 mm etches cleanly and still bridges with a small blob of solder. Pads are labelled on the bottom silkscreen; from the solder side they read 3V3 · C · G. Bridge **only one side**: bridging all three shorts 3V3 to GND.

Each pin can be an input or an output in software. The 330 Ω resistor limits the current to ~10 mA if a pin is set as an output and the button shorts it to the other rail. GPIO34–39 were avoided because they are input-only and have no internal pull-ups.

```yaml
binary_sensor:
  - platform: gpio
    name: "Desk button 1"
    pin:
      number: GPIO26
      mode: {input: true, pullup: true}   # JP1 bridged C-G
      inverted: true
```

## Repository layout
| Path | Contents |
|---|---|
| `DeskController.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 10 project, schematic, board |
| `DeskController.kicad_sym`, `DeskController.pretty/` | Project-local symbols (ESP32 DevKit, buck module) and footprints (ESP32 socket, ZX-001 pads, PSU outline, zip-tie slots) |
| `sym-lib-table`, `fp-lib-table` | Point KiCad at the project-local libraries (`${KIPRJMOD}`) |
| `tools/` | Python generator that builds the schematic and board from `tools/design.py`. Run `tools/build.sh` (uses KiCad's bundled Python) to regenerate and re-check. Editing the board by hand in KiCad works too; the scripts just overwrite it. |
| `fab/` | Generated outputs: schematic PDF, renders, laser SVGs, Gerbers + drill |

## Manufacturing (home laser-etched, 2-layer)
Board: 160 × 110 mm. Connectors and the ESP32 socket are through-hole on top; all SMD parts are on the **bottom**.

- **Everything is routed on the bottom copper (B.Cu)**, except one top-layer trace that carries 3V3 to the four solder jumpers. That trace uses **5 vias**: one near the ESP32's 3V3 pin and one below each solder jumper's 3V3 pad. At home a via is a drilled hole with a short wire soldered on both sides.
- The rest of the top copper is an optional ground pour, cleared under the PSU module and AC cord.
- SMD sizes are hand-solderable: 1206 resistors/LEDs, PC817 in its SMD 4-pin package, electrolytics as 8 mm / 10 mm SMD cans.
- The 12 V / 5 V power LEDs are on the bottom side, so they shine downward.
- `fab/laser_BOTTOM_B.Cu_mirrored.svg`: bottom copper, mirrored for engraving from the bottom side. Black = copper to keep. Holes are drawn at their real size, so they double as drill centre marks.
- `fab/laser_TOP_F.Cu.svg`: top copper (ground pour + the 3V3 jumper trace). Line it up with the bottom using the drill holes.
- `fab/gerber/`: Gerbers (incl. bottom paste) + Excellon drill + drill map, for ordering from a fab instead.
- Barrel-jack and USB-A shell pads are slots: drill round and oversized, or drill two holes and file between them.

## Bill of materials
| Ref | Part |
|---|---|
| J1, J4, J5 | 2-pin PCB screw terminal, 5.08 mm (Phoenix MKDS 1,5 style) |
| J9 | 6-pin PCB screw terminal, 5.08 mm (or 3× 2-pin side by side) |
| J2, J3 | DC barrel jack 5.5 × 2.1 mm, PCB horizontal |
| J6–J8 | USB-A female, THT right-angle (Molex 67643 footprint) |
| J10 / J11 | 1×15 / 1×2 male header, 2.54 mm |
| J12–J15 | 1×2 male header (buttons) |
| JP1–JP4 | 3-pad solder jumper (copper only, no part) |
| U1 | ESP32-WROOM-32 DevKit V1, 30-pin, on 2× 1×15 female headers |
| U2 | LM2596S DC-DC module ZX-001 |
| U3–U5 | PC817 optocoupler, SMD 4-pin (gull-wing) |
| C1 | 470 µF 25 V SMD electrolytic, 10 × 10 mm |
| C2 | 470 µF 10 V SMD electrolytic, 8 × 10 mm |
| R1 / R2 | 2.2 kΩ / 1 kΩ, 1206 (LED resistors) |
| R3–R5 | 220 Ω, 1206 (optocoupler LEDs) |
| R6–R9 | 330 Ω, 1206 (button GPIO protection) |
| D1, D2 | Green LED, 1206 |
| PS1 | WX-DC2405 AC-DC module + 4× M3 standoffs (≥ 10 mm) |
| H1, H2 | M3 holes for mounting the board in the stand |

## Wiring
- **AC:** IEC inlet (preferably fused) → module AC terminal. Strain-relieve the cord with zip ties through ZT1/ZT2.
- **Module DC+ / DC−** → J1 (`+` top, `−` bottom).
- **J9** → across each switch's push button. **C** = the button leg that sits high (measure ~3.3–5 V), **E** = the leg on the switch's GND. The optocoupler shorts the button while the GPIO is high.
- **J6–J8** → USB-A to micro-USB cables to the switches.

## Switch firmware (ESPHome example)
```yaml
output:
  - {platform: gpio, pin: GPIO32, id: sw1_out}
  - {platform: gpio, pin: GPIO33, id: sw2_out}
  - {platform: gpio, pin: GPIO25, id: sw3_out}
button:
  - platform: output
    name: "HDMI switch 1"
    output: sw1_out
    duration: 150ms
  # repeat for sw2_out / sw3_out
```

## Open items / review requests
- **ZX-001 IN/OUT orientation:** the footprint puts OUT on the left end and IN on the right (labelled on the silkscreen). Check this against the module's own markings before soldering.
- Confirm the ESP32 board is the 30-pin (2×15) variant before etching.
- Check the barrel-jack and USB-A footprints against the parts bought.
- Fusing: currently relies on the PSU module's internal fuse plus a fused IEC inlet.
