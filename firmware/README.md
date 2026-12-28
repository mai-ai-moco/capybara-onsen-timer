# Firmware — Capybara Onsen Timer

CircuitPython firmware for the Seeed XIAO RP2040 on the Capybara
Onsen Timer board. One file, no build step.

## Install

1. Flash CircuitPython 9.x for the **Seeed XIAO RP2040** onto the module
   (hold BOOT while plugging in USB-C, copy the `.uf2` to the drive that
   appears).
2. Copy the `adafruit_ssd1306` library (from the Adafruit CircuitPython
   Bundle) into `/lib` on the `CIRCUITPY` drive.
3. Copy `code.py` from this folder to the root of `CIRCUITPY`.
4. Reset the board. The capybara appears in its tub on the OLED.

## How to use

- **+TIME** (right button) — while idle or paused, cycle the set time
  25 → 5 → 10 → 15 minutes; while running, add 1 minute.
- **START** (centre button) — start / pause.
- **RESET** (left button) — back to the set time, stopped.
- While the timer runs, steam rises and yuzu appear in the tub as
  your focus builds up; the three LEDs light with your progress.
  At 00:00 the LEDs chase and the buzzer plays a fanfare.

## Pin map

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

Buttons are wired to GND and use the RP2040 internal pull-ups.
The OLED is expected at I2C address `0x3C` (most 0.96" SSD1306 modules;
if yours is `0x3D`, change `addr=` in `code.py`).
