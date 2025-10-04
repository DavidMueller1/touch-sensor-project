from machine import Pin
import time
import neopixel

# CONFIG
LED_COLOR = (255, 0, 10)
LED_PIN = 14
SENSOR_PIN = 15


internalLed = Pin("LED", Pin.OUT)
sensor = Pin(SENSOR_PIN,Pin.IN)
np = neopixel.NeoPixel(Pin(LED_PIN), 1)
npLed = np[0]

ledOn = False
updated = False


def setLED(on):
    if on:
        np[0] = LED_COLOR
        internalLed.on()
    else:
        np[0] = (0, 0, 0)
        internalLed.off()
    np.write()

setLED(False)
time.sleep(0.5)
setLED(True)
time.sleep(0.5)
setLED(False)
time.sleep(0.5)
setLED(True)
time.sleep(0.5)
setLED(False)

while True:
    # MINIMAL CODE
    # if sensor.value() == 0:
    #     setLED(True)
    # else:
    #     setLED(False)

    # TOGGLE CODE
    if sensor.value() == 1 and not updated:
        updated = True
        if ledOn:
            print("Off")
            ledOn = False
            setLED(False)
        else:
            print("On")
            ledOn = True
            setLED(True)
    elif sensor.value() == 0 and updated:
        updated = False
