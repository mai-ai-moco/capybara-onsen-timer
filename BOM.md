# Bill of Materials — Capybara Onsen Timer

| Ref | Part | Value / spec | Package | Qty | Notes |
|---|---|---|---|---|---|
| U1 | Seeed XIAO RP2040 | RP2040 module, USB-C | castellated 14P | 1 | hand-solder; USB-C at board bottom edge |
| J1 | OLED module | SSD1306 128×64 I2C 0.96" | 4P header 2.54 mm | 1 | pin order GND-VCC-SCL-SDA; verify before soldering |
| SW1–SW3 | Tactile switch | 6×6 mm | THT 4P | 3 | RESET / START / +TIME |
| BZ1 | Piezo buzzer | passive, Ø12 mm | THT 2P, 6.5 mm pitch | 1 | PWM drive via R1 |
| R1 | Resistor | 100 Ω | 0805 | 1 | buzzer series |
| R2–R4 | Resistor | 220 Ω | 0805 | 3 | LED current limit |
| R5–R6 | Resistor | 4.7 kΩ | 0805 | 2 | I2C pull-ups; DNP if OLED module has its own |
| C1 | Capacitor | 100 nF | 0805 | 1 | OLED decoupling |
| D1–D3 | LED | any colour (yuzu yellow suggested) | 0805 | 3 | progress lights; pad 1 = cathode (GND) |
| H1–H4 | Mounting hole | M3 | NPTH Ø3.2 mm | 4 | |

All SMD parts are standard catalogue parts (PCBWay assembly / LCSC).
The XIAO module and OLED module are hand-soldered after assembly.
Same BOM as the sibling Goal Post Game board.
