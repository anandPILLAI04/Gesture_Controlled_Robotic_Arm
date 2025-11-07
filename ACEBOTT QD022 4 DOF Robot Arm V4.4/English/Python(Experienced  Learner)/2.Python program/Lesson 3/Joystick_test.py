import time
from machine import Pin, ADC

#Define the pin of the joystick
left_X = ADC(Pin(32), atten=ADC.ATTN_11DB)
left_Y = ADC(Pin(33), atten=ADC.ATTN_11DB)
left_key = Pin(34, Pin.IN)

while True:#Print the value of the joystick module
    print(f'x:{left_X.read()} y:{left_Y.read()} z:{left_key.value()}')
    time.sleep(0.1)
