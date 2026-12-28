# Capybara Onsen Timer ♨️

![Capybara Onsen Timer board](images/discord-card.svg)

A 25-minute focus timer that soaks with a capybara. Every winter,
zoos all over Japan let their capybaras bathe in open-air hot-spring
tubs, often with yuzu citrus floating in the water — a beloved
seasonal sight. This board shrinks that bath onto a PCB: press
**START**, focus for 25 minutes, and watch the steam rise and the
yuzu gather around the capybara on the little OLED. When time is up,
the three LEDs chase and the buzzer plays a fanfare.

![OLED demo](images/oled-demo.svg)

## The story

The capybara open-air bath is a winter tradition at zoos across
Japan: the world's largest rodent, blissfully soaking in steaming
water with a yuzu balanced on its head. Mai Yamamoto and her AI
partner **Moko (Muse)** turned it into a Pomodoro-style timer for
the fabPlane **Retro Board Jam** (19–31 December 2026) — concept,
story and final calls by Mai; schematic, layout, silkscreen art,
firmware and this README produced with Muse, checked by Mai as we
went. It is the sibling board of our
[Goal Post Game](https://github.com/mai-ai-moco/goal-post-game) and
shares its circuit: same module, same buttons, completely different
bath.

## How to use

1. Press **+TIME** to choose 25 / 5 / 10 / 15 minutes (25 is the
   classic focus soak).
2. Press **START** and get to work. The capybara soaks on the OLED;
   steam rises, yuzu appear one by one as your focus builds up, and
   the three LEDs light up with your progress.
3. **START** again pauses; **+TIME** while running adds a minute;
   **RESET** goes back to the set time.
4. At 00:00 the LEDs chase and the buzzer plays a fanfare. Bath time
   over — take a break.

## Hardware

- 2-layer board, 96 × 97 mm, silkscreen capybara in a wooden tub,
  yuzu and steam on both sides
- Seeed **XIAO RP2040** module (USB-C power, castellated pads,
  hand-soldered)
- 0.96" **SSD1306 OLED** 128×64, I2C, on a 4-pin header
  (**check the module pin order is GND–VCC–SCL–SDA before soldering**;
  pin names are printed on the silkscreen)
- 3× 6×6 mm tactile switches (RESET / START / +TIME)
- Passive piezo buzzer (PWM melodies)
- 3× 0805 LEDs (yuzu yellow suggested) + 220 Ω resistors
- I2C pull-ups 4.7 kΩ ×2 (omit if your OLED module already has them)
- 100 nF decoupling at the OLED header
- USB power only; no battery circuitry — deliberately simple, so the
  board is easy to manufacture and assemble (SMD parts are standard
  PCBWay/LCSC catalogue parts; the two modules are hand-soldered)

### Pin map (XIAO RP2040)

| Signal | XIAO pin | GPIO |
|---|---|---|
| OLED SDA | D4 | GPIO6 (I2C1) |
| OLED SCL | D5 | GPIO7 (I2C1) |
| Button RESET | D0 | GPIO26 |
| Button START | D1 | GPIO27 |
| Button +TIME | D2 | GPIO28 |
| Buzzer (PWM) | D3 | GPIO29 |
| LED left | D7 | GPIO1 |
| LED centre | D8 | GPIO2 |
| LED right | D6 | GPIO0 |

Buttons are wired to GND; the firmware uses the RP2040 internal
pull-ups.

## Assembly

1. Order the 2-layer board from the Gerbers in `manufacturing/`
   (or open the KiCad project and export your own).
2. Solder the 0805 parts (R1–R6, C1, D1–D3; LED pad 1 = cathode/GND).
   R5–R6 (I2C pull-ups) can be omitted if your OLED module has its own.
3. Solder the tactile switches SW1–SW3 and buzzer BZ1.
4. Hand-solder the XIAO RP2040 module (U1, castellated pads, USB-C at
   the bottom edge) and the OLED header (J1) — **check the OLED module
   pin order is GND–VCC–SCL–SDA first**; pin names are on the silkscreen.
5. Flash the firmware (below), plug in USB-C, and soak.

## Firmware

CircuitPython, single file — see [`firmware/`](firmware/README.md) for
install steps. Flash CircuitPython 9.x for the XIAO RP2040, add the
`adafruit_ssd1306` library, copy `firmware/code.py`, and focus.

## Files

- `capybara-onsen-timer.kicad_pro` / `.kicad_sch` / `.kicad_pcb` — KiCad 7 project
- `firmware/code.py` — timer firmware (CircuitPython)
- `images/discord-card.svg` — presentation card
- `images/board-render.svg` / `board-render-back.svg` — board renders
- `images/oled-demo.svg` — simulated OLED timer
- `manufacturing/` — Gerbers (2-layer) + Excellon drill, exported
  from KiCad 7.0.11
- `BOM.md` — bill of materials
- `LICENSE` — MIT

## Status

- 2026-12-28: designed during the Retro Board Jam build period as a
  second entry, reusing the verified circuit and routing of the Goal
  Post Game board with new silkscreen artwork (capybara, tub, yuzu,
  steam), firmware and renders. Checks: connectivity identical to the
  verified sibling board (all 15 nets; only the XIAO's unused pins are
  unconnected); no via sits on a foreign track (≥0.15 mm clearance);
  silkscreen clear of all pads and inside the board outline; GND zones
  filled and saved, Gerbers + drill exported and verified to contain
  the ground pours; firmware syntax checked. Not yet tested on real
  hardware.

## License

MIT — see `LICENSE`. Designed with AI assistance (Muse / Moko), as
required to disclose by the Retro Board Jam rules.
