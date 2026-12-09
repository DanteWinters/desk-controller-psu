# DeskController

A single PCB that tidies up the electronics in my desk stand. It takes 12 V from an external power supply and distributes 12 V and 5 V. An ESP32 (through Home Assistant) presses the buttons on two HDMI switches and a USB switch, and there are four general-purpose button inputs to use until a touchscreen is added.

| Top | Bottom (copper + SMD side) |
|---|---|
| ![Top render](fab/render_top.png) | ![Bottom render](fab/render_bottom.png) |

**Status:** v3 design, not yet built or tested in hardware. ERC and DRC are clean in KiCad 10.

### Changes in v3
- **Single-sided.** Every track is on the bottom copper: no top copper and no vias. 5 V reaches the ESP32 by running between its two header rows (under the module), and the 3V3 rail for the buttons runs underneath the four 330 Ω SMD resistors, between their pads.
- **Power supply removed from the board.** 12 V comes in from an external supply on J1, a 2-position 7.62 mm barrier screw terminal.
- **Smaller: 114 × 83 mm**, so it fits a 100 × 150 mm copper sheet. The ZX-001 module (U2) stands upright, with its input on the 12 V trunk at the top and its output at the bottom.
- Switch outputs are now **SW1 = IO25, SW2 = IO33, SW3 = IO32**, on three 2-way 5.0 mm screw terminals at the top edge (J9 = SW1, J10 = SW2, J11 = SW3).
- Connectors renumbered so identical ones sit together: J1–J3 are the three 7.62 mm barrier terminals (12 V in + two direct 12 V outputs), J4/J5 the barrel jacks, J9–J11 the switch outputs, J12–J15 the buttons, J16 the 5 V aux header, J17 the expansion header.
- Button connectors J12–J15 are 2-way 5.0 mm screw terminals (same part as J9–J11) instead of pin headers.

### Earlier changes
- v2.1: button jumpers are 3-pad solder jumpers instead of pin headers.
- v2: LM2596S ZX-001 buck module; all resistors, capacitors, LEDs and optocouplers SMD; 2 barrel jacks + 2 screw-terminal 12 V outputs; 4 button GPIOs.

## What's on the board
| Block | Details |
|---|---|
| **12 V in** | J1: 2-position barrier screw terminal, 7.62 mm pitch, 1.5 mm holes (`−` left, `+` right), wire side facing the top edge. 470 µF bulk cap, power LED. |
| **12 V out** | J2 + J3: same barrier terminal as J1, for wiring directly. J4 barrel jack (USB hub), J5 barrel jack (USB charger). |
| **5 V** | LM2596S ZX-001 module (U2, pads 39.5 × 17.78 mm, mounted upright: IN at the top, OUT at the bottom), 470 µF bulk cap, power LED, 3× USB-A sockets for the 2 HDMI switches + the USB switch (via USB-A → micro-USB cables). Also feeds the ESP32 VIN. |
| **ESP32** | DevKit V1 30-pin (2×15, 25.4 mm row spacing) on female headers, USB end facing left, antenna end facing right over a no-pour area. |
| **Switch control** | IO25 / IO33 / IO32 → 220 Ω → PC817 optocoupler → J9 / J10 / J11 (2-way 5.0 mm terminals, E left, C right), wired across each switch's push button. These GPIOs stay quiet during boot, so the switches don't toggle when the ESP32 resets. |
| **Buttons** | 4 blocks: 2-way 5.0 mm screw terminal J12–J15 (IO left, C right) + solder jumper JP1–JP4 (see below). |
| **Expansion** | J17 (1×15) mirrors the ESP32's right-hand pin row for a future touchscreen: SPI `18 SCK · 23 MOSI · 19 MISO · 5 CS`, I²C `21 SDA · 22 SCL`, spare `4 · 16 · 17 · 2 · 15`, GND, 3V3. J16 = 5 V + GND for display power. |

ESP32 pin 14 (GND, top row) is deliberately left unconnected on the board: the DevKit joins its GND pins on its own PCB, and pin 29 (GND) is connected here.

## Button GPIOs (J12–J15 + JP1–JP4)
```
ESP GPIO ──330Ω── IO ┤button├ COM        JPn (solder jumper, bottom side):  [3V3] [C] [G]
                                          bridge C–G   : press = LOW   → use internal pull-UP
                                          bridge C–3V3 : press = HIGH  → use internal pull-DOWN
```
| Block (left → right) | GPIO |
|---|---|
| BTN1 (J12 / JP1) | IO13 |
| BTN2 (J13 / JP2) | IO14 (pulses briefly at boot; harmless for a button) |
| BTN3 (J14 / JP3) | IO27 |
| BTN4 (J15 / JP4) | IO26 |

JP1–JP4 use KiCad's standard `SolderJumper_3_Open` symbol with a project footprint (`SolderJumper-3_Open_Pad1.5x2.0mm_Gap0.5mm`). KiCad's stock solder-jumper footprints have ~0.25 mm gaps, too fine for laser etching; 0.5 mm etches cleanly and still bridges with a small blob of solder. The pads are labelled on the bottom silkscreen. Bridge **only one side**: bridging all three shorts 3V3 to GND.

Each pin can be an input or an output in software. The 330 Ω resistor limits the current to ~10 mA if a pin is set as an output and the button shorts it to the other rail. GPIO34–39 were avoided because they are input-only and have no internal pull-ups.

```yaml
binary_sensor:
  - platform: gpio
    name: "Desk button 1"
    pin:
      number: GPIO13
      mode: {input: true, pullup: true}   # JP1 bridged C-G
      inverted: true
```

## Repository layout
| Path | Contents |
|---|---|
| `DeskController.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 10 project, schematic, board |
| `DeskController.kicad_sym`, `DeskController.pretty/` | Project-local symbols (ESP32 DevKit, buck module) and footprints (ESP32 socket, ZX-001 pads, barrier terminal, 5.0 mm screw terminal, solder jumper) |
| `sym-lib-table`, `fp-lib-table` | Point KiCad at the project-local libraries (`${KIPRJMOD}`) |
| `tools/` | Python generator that builds the schematic and board from `tools/design.py`. Run `tools/build.sh` (uses KiCad's bundled Python) to regenerate and re-check. Editing the board by hand in KiCad works too, but then don't run the scripts: they overwrite the board. |
| `fab/` | Generated outputs: schematic PDF, renders, laser SVG, Gerbers + drill |

## Manufacturing (home laser-etched, single-sided)
Board: 114 × 83 mm (fits a 100 × 150 mm sheet). Use single-sided copper clad, copper on the bottom.

- **All copper is on the bottom (B.Cu).** Connectors and the ESP32 socket are through-hole on top. All SMD parts (resistors, capacitors, LEDs, optocouplers) and the solder jumpers are on the bottom.
- Rules: tracks ≥ 0.6 mm (12 V = 2.5 mm, 5 V = 2 mm), clearance ≥ 0.4 mm. The rest of the bottom is a ground pour, except under the ESP32 antenna.
- `fab/laser_BOTTOM_B.Cu_mirrored.svg`: bottom copper, mirrored for engraving from the bottom side. Black = copper to keep. Holes are drawn at their real size, so they double as drill centre marks.
- `fab/gerber/`: Gerbers (bottom copper, silkscreen, bottom paste) + Excellon drill + drill map, for ordering from a fab instead.
- Barrel-jack and USB-A shell pads are slots: drill round and oversized, or drill two holes and file between them.
- The 12 V / 5 V power LEDs are on the bottom side, so they shine downward.

## Bill of materials
| Ref | Part |
|---|---|
| J1 | 2-position barrier screw terminal, 7.62 mm pitch, 1.2 × 0.6 mm pins (cut down from a 4-position if needed) |
| J2, J3 | same as J1 (direct 12 V outputs) |
| J4, J5 | DC barrel jack 5.5 × 2.1 mm, PCB horizontal |
| J9–J11 | 2-position PCB screw terminal, 5.0 mm pitch (KF301 style), 7.6 mm deep, pin 3.4 mm from the wire face, 1.3 mm holes |
| J6–J8 | USB-A female, THT right-angle (Molex 67643 footprint) |
| J12–J15 | same as J9–J11 (buttons) |
| J17 / J16 | 1×15 / 1×2 male header, 2.54 mm |
| JP1–JP4 | 3-pad solder jumper (copper only, no part) |
| U1 | ESP32-WROOM-32 DevKit V1, 30-pin, on 2× 1×15 female headers |
| U2 | LM2596S DC-DC module ZX-001 (set to 5.0 V before fitting) |
| U3–U5 | PC817 optocoupler, SMD 4-pin (gull-wing) |
| C1 | 470 µF 25 V SMD electrolytic, 10 × 10 mm |
| C2 | 470 µF 10 V SMD electrolytic, 8 × 10 mm |
| R1 / R2 | 2.2 kΩ / 1 kΩ, 1206 (LED resistors) |
| R3–R5 | 220 Ω, 1206 (optocoupler LEDs) |
| R6–R9 | 330 Ω, 1206 (button GPIO protection; they also bridge the 3V3 rail) |
| D1, D2 | Green LED, 1206 |
| H1–H3 | M3 mounting holes |

## Wiring
- **12 V supply** → J1 (`−` left, `+` right).
- **J2 / J3** → anything that needs 12 V directly (`−` left, `+` right).
- **J9 / J10 / J11** → across the push button of SW1 / SW2 / SW3 (E left, C right). **C** = the button leg that sits high (measure ~3.3–5 V), **E** = the leg on the switch's GND. The optocoupler shorts the button while the GPIO is high.
- **J6–J8** → USB-A to micro-USB cables to the switches.

## Switch firmware (ESPHome example)
```yaml
output:
  - {platform: gpio, pin: GPIO25, id: sw1_out}
  - {platform: gpio, pin: GPIO33, id: sw2_out}
  - {platform: gpio, pin: GPIO32, id: sw3_out}
button:
  - platform: output
    name: "HDMI switch 1"
    output: sw1_out
    duration: 150ms
  # repeat for sw2_out / sw3_out
```

## Open items / review requests
- **J1 orientation:** the footprint assumes the wire/screw side is the side away from the pins (pins 2 mm from the back edge, as in the drawing). The terminal's wire side faces the top board edge. Check against the part. Same for J2/J3.
- **5.0 mm terminal orientation (J9–J15):** the footprint assumes the wire entry is the straight 7 mm face, 3.4 mm from the pins (4.2 mm from the sloped back), facing up / towards the top edge. Holes are 1.3 mm for the 0.8 mm pins.
- **ZX-001 IN/OUT orientation:** the module stands upright with IN at the top and OUT at the bottom (labelled on the silkscreen). Check against the module's own markings before soldering.
- **5 V under the antenna:** the 5 V track runs under the ESP32's antenna end (there's no ground pour there). This is a common compromise, but it may slightly reduce Wi-Fi range.
- Confirm the ESP32 board is the 30-pin (2×15) variant before etching.
- Check the barrel-jack and USB-A footprints against the parts bought.
- No fuse on the 12 V input: use a fused supply or an inline fuse.
