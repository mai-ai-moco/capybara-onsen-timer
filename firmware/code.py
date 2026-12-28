"""
Capybara Onsen Timer - firmware for the Retro Board Jam board.

Hardware: Seeed XIAO RP2040 + SSD1306 128x64 I2C OLED + 3 buttons
(RESET / START / +TIME) + passive piezo buzzer + 3 LEDs.
Same circuit as its sibling board, the Goal Post Game.

Pin map (matches the KiCad schematic):
    OLED SDA  D4 (GPIO6, I2C1)     OLED SCL  D5 (GPIO7, I2C1)
    RESET     D0 (GPIO26)          START     D1 (GPIO27)
    +TIME     D2 (GPIO28)          Buzzer    D3 (GPIO29, PWM)
    LED left  D7 (GPIO1)           LED centre D8 (GPIO2)
    LED right D6 (GPIO0)
Buttons are wired to GND and use the internal pull-ups.

The idea: every winter, zoos all over Japan let their capybaras soak
in open-air hot-spring baths, often with yuzu citrus floating in the
water. This board turns that into a focus timer. Set 25 minutes,
press START, and work while the capybara soaks. The longer you focus,
the more steam rises and the more yuzu appear in the tub. When time
is up, the LEDs chase and the buzzer plays a little fanfare.

    START  start / pause
    +TIME  while idle or paused: cycle 25 -> 5 -> 10 -> 15 -> 25 min
           while running: add 1 minute
    RESET  back to the set time, stopped

Runs on CircuitPython 9.x for the XIAO RP2040. Needs the
adafruit_ssd1306 library in /lib on the CIRCUITPY drive.
Designed by Mai Yamamoto with her AI partner Moko (Muse).
"""

import time

import board
import busio
import digitalio
import pwmio
import adafruit_ssd1306

# ---------------------------------------------------------------- hardware
i2c = busio.I2C(board.D5, board.D4)  # SCL, SDA
oled = adafruit_ssd1306.SSD1306_I2C(128, 64, i2c, addr=0x3C)


def make_button(pin):
    btn = digitalio.DigitalInOut(pin)
    btn.direction = digitalio.Direction.INPUT
    btn.pull = digitalio.Pull.UP
    return btn


btn_reset = make_button(board.D0)
btn_start = make_button(board.D1)
btn_time = make_button(board.D2)
buttons = (btn_reset, btn_start, btn_time)

leds = []
for pin in (board.D7, board.D8, board.D6):  # left, centre, right
    led = digitalio.DigitalInOut(pin)
    led.direction = digitalio.Direction.OUTPUT
    leds.append(led)

buzzer = pwmio.PWMOut(board.D3, duty_cycle=0, frequency=440, variable_frequency=True)


def beep(freq, seconds):
    buzzer.frequency = freq
    buzzer.duty_cycle = 32768
    time.sleep(seconds)
    buzzer.duty_cycle = 0


def fanfare():
    # A gentle "bath time is over" chime (original).
    for freq, dur in ((659, 0.16), (784, 0.16), (1047, 0.32),
                      (784, 0.16), (1047, 0.55)):
        beep(freq, dur)
        time.sleep(0.04)


def set_leds(pattern):
    for led, on in zip(leds, pattern):
        led.value = bool(on)


# ------------------------------------------------------------------- sprites
# Capybara head, front view, 20x13 - same sprite as the silkscreen art.
CAPY = (
    ".##..............##.",
    ".###............###.",
    "..################..",
    ".##################.",
    ".##################.",
    ".###..########..###.",
    ".##################.",
    ".##################.",
    "..################..",
    "..######....######..",
    "..#####.####.#####..",
    "..################..",
    "...##############...",
)
YUZU = (  # 7x7 citrus with a leaf
    "....##.",
    "..####.",
    ".######",
    "#######",
    "#######",
    ".#####.",
    "..###..",
)


def draw_sprite(rows, x, y, scale=1):
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == "#":
                if scale == 1:
                    oled.pixel(x + i, y + j, 1)
                else:
                    oled.fill_rect(x + i * scale, y + j * scale, scale, scale, 1)


def draw_steam(cx, y_bottom, phase, height=12):
    """A wavy column of steam; phase animates the wiggle."""
    for i in range(height):
        x = cx + (2 if (i // 3 + phase) % 2 else -2)
        oled.pixel(x, y_bottom - i, 1)
        oled.pixel(x + 1, y_bottom - i, 1)


def draw_tub(yuzu_count, phase):
    """Capybara soaking in a wooden tub, yuzu floating beside it."""
    # steam first (behind nothing, just above the water)
    draw_steam(18, 26, phase)
    draw_steam(108, 26, phase + 1)
    # head with a yuzu on top
    draw_sprite(YUZU, 60, 8)
    draw_sprite(CAPY, 44, 16, scale=2)  # 40x26, y 16..42
    # floating yuzu appear as focus time builds up
    spots = ((16, 40), (30, 44), (92, 44), (106, 40), (22, 47), (100, 47))
    for i in range(min(yuzu_count, len(spots))):
        draw_sprite(YUZU, spots[i][0], spots[i][1])
    # tub: rim, slanted sides, plank lines
    oled.fill_rect(8, 44, 112, 3, 1)
    for i in range(14):
        oled.pixel(12 + i // 3, 47 + i, 1)
        oled.pixel(115 - i // 3, 47 + i, 1)
    oled.hline(16, 61, 96, 1)
    for x in (36, 64, 92):
        oled.vline(x, 48, 12, 1)


def text_centered(s, y):
    oled.text(s, max(0, (128 - len(s) * 8) // 2), y, 1)


def fmt(seconds):
    seconds = max(0, int(seconds + 0.999))
    return "%02d:%02d" % (seconds // 60, seconds % 60)


# --------------------------------------------------------------------- timer
PRESETS = (25, 5, 10, 15)  # minutes; +TIME cycles while idle/paused


def main():
    preset_idx = 0
    set_seconds = PRESETS[0] * 60
    remaining = float(set_seconds)
    running = False
    finished = False
    last_tick = time.monotonic()
    prev = [b.value for b in buttons]
    frame = 0
    fanfare_played = False

    while True:
        now = time.monotonic()
        dt = now - last_tick
        last_tick = now
        frame += 1

        # buttons (falling edge = press)
        for idx, btn in enumerate(buttons):
            if prev[idx] and not btn.value:
                if idx == 0:  # RESET
                    remaining = float(set_seconds)
                    running = False
                    finished = False
                    fanfare_played = False
                    beep(440, 0.08)
                elif idx == 1:  # START / pause
                    if finished:
                        remaining = float(set_seconds)
                        finished = False
                        fanfare_played = False
                    running = not running
                    beep(880 if running else 587, 0.08)
                else:  # +TIME
                    if running:
                        remaining += 60
                        set_seconds += 60
                    else:
                        preset_idx = (preset_idx + 1) % len(PRESETS)
                        set_seconds = PRESETS[preset_idx] * 60
                        remaining = float(set_seconds)
                        finished = False
                        fanfare_played = False
                    beep(740, 0.08)
            prev[idx] = btn.value

        if running and not finished:
            remaining -= dt
            if remaining <= 0:
                remaining = 0
                running = False
                finished = True

        # how soaked is the capybara? 0..6 yuzu by elapsed fraction
        elapsed_frac = 0.0
        if set_seconds > 0:
            elapsed_frac = max(0.0, min(1.0, 1.0 - remaining / set_seconds))
        yuzu_count = int(elapsed_frac * 6.999) if (running or finished or elapsed_frac > 0) else 0

        oled.fill(0)
        if finished:
            text_centered("TIME UP!", 0)
            draw_tub(6, frame // 4)
            set_leds((frame % 3 == 0, frame % 3 == 1, frame % 3 == 2))
            if not fanfare_played:
                oled.show()
                fanfare()
                fanfare_played = True
        else:
            text_centered(fmt(remaining), 0)
            draw_tub(yuzu_count, frame // 6)
            if running:
                # LEDs fill up with progress, like the tub filling
                lit = int(elapsed_frac * 3.999)
                set_leds(tuple(i < lit for i in range(3)))
            else:
                set_leds((frame % 20 < 10, False, frame % 20 < 10))
                if remaining == set_seconds:
                    oled.text("START?", 0, 56, 1)
                else:
                    oled.text("PAUSED", 0, 56, 1)
        oled.show()
        time.sleep(0.05)


main()
