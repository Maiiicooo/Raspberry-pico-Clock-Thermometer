import time
import board, busio, displayio
import adafruit_ds3231
from adafruit_st7735r import ST7735R
from adafruit_display_text import label
from adafruit_bitmap_font import bitmap_font

def c_to_f(celsius):
    return (celsius * 1.8) + 32

def set_min_max_temperature():
    global min_temperature, max_temperature
    if temperature > max_temperature:
        max_temperature = temperature
    if temperature < min_temperature:
        min_temperature = temperature

def update_labels():
    global temperature
    minutes = "{:02}".format(t.tm_min)
    date_label.text = f"{days[int(t.tm_wday)]}, {t.tm_mday}/{t.tm_mon}/{t.tm_year}"
    time_label.text = f"{t.tm_hour}:{minutes}"
    
    temperature = round(rtc.force_temperature_conversion(), 1)
    temperature_string = f"{temperature}°C"
    if not metric:
        temperature = round(c_to_f(temperature), 1)
        temperature_string = f"{temperature}°F"
    
    temperature_value_label.text = temperature_string
    set_min_max_temperature()
    
    if metric:
        max_temperature_value_label.text = f"{max_temperature}°C"
        min_temperature_value_label.text = f"{min_temperature}°C"
    else:
        max_temperature_value_label.text = f"{max_temperature}°F"
        min_temperature_value_label.text = f"{min_temperature}°F"

    print(f"The date is {days[int(t.tm_wday)]} {t.tm_mday}/{t.tm_mon}/{t.tm_year}")
    print("The time is {}:{:02}:{:02}".format(t.tm_hour, t.tm_min, t.tm_sec))
    print(f"Temperature: {temperature}")
    print(f"Min Temperature: {min_temperature}")
    print(f"Max Temperature: {max_temperature}\n")

# Dagen
days = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")

# RTC setup
i2c = busio.I2C(board.GP1, board.GP0)
rtc = adafruit_ds3231.DS3231(i2c)

metric = True  # True = °C, False = °F

# Set tijd (eerste run)
set_time = time.struct_time((2025, 12, 28, 17, 12, 00, 2, -1, -1))
print("Setting time to:", set_time)
rtc.datetime = set_time

# Display setup voor v9
displayio.release_displays()
spi = busio.SPI(clock=board.GP10, MOSI=board.GP11)
display_bus = displayio.FourWire(
    spi,
    command=board.GP16,
    chip_select=board.GP18,
    reset=board.GP17
)
display = ST7735R(display_bus, width=128, height=160, rotation=0, bgr=True)

# Initialiseer labels
font = bitmap_font.load_font("fonts/terminal.bdf")
ui = displayio.Group()
display.root_group = ui  # v9 vereist .root_group i.p.v. .show()

date_label = label.Label(font, color=0x00FF00, text="Date")
date_label.anchor_point = (0.5, 0.0)
date_label.anchored_position = (64, 5)

time_label = label.Label(font, color=0xFFFFFF)
time_label.anchor_point = (0.5, 0.0)
time_label.anchored_position = (64, 20)
time_label.scale = 3

temperature_label = label.Label(font, color=0x00FF00, text="TEMPERATURE")
temperature_label.anchor_point = (0.5, 0.0)
temperature_label.anchored_position = (64, 64)

min_temperature_label = label.Label(font, color=0x0000FF, text="MIN")
min_temperature_label.anchor_point = (1.0, 0.0)
min_temperature_label.anchored_position = (110, 125)

max_temperature_label = label.Label(font, color=0xFF0000, text="MAX")
max_temperature_label.anchor_point = (0.0, 0.0)
max_temperature_label.anchored_position = (18, 125)

temperature_value_label = label.Label(font, color=0xFFFFFF)
temperature_value_label.anchor_point = (0.5, 0.0)
temperature_value_label.anchored_position = (64, 75)
temperature_value_label.scale = 3

max_temperature_value_label = label.Label(font, color=0xFFFFFF)
max_temperature_value_label.anchor_point = (0.0, 0.0)
max_temperature_value_label.anchored_position = (10, 140)

min_temperature_value_label = label.Label(font, color=0xFFFFFF)
min_temperature_value_label.anchor_point = (1.0, 0.0)
min_temperature_value_label.anchored_position = (120, 140)

# Voeg labels toe aan UI
ui.append(date_label)
ui.append(time_label)
ui.append(temperature_label)
ui.append(min_temperature_label)
ui.append(max_temperature_label)
ui.append(temperature_value_label)
ui.append(min_temperature_value_label)
ui.append(max_temperature_value_label)

# Initialiseer temperatuur
min_temperature = 100.0
max_temperature = 0.0
temperature = 0

while True:
    t = rtc.datetime
    update_labels()
    time.sleep(1)
