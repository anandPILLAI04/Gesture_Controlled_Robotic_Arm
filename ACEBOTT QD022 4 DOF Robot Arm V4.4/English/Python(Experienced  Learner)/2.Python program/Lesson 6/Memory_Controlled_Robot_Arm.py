import time
from libs.joystick_control import *

# Define the GPIO pin numbers connected to different parts of the robotic arm
chassis_pin = 5    # Chassis control pin
shoulder_pin = 16  # Shoulder control pin
elbow_pin = 17     # Elbow control pin
claws_pin = 18     # Claws control pin
ARM_init(chassis_pin, shoulder_pin, elbow_pin,claws_pin)

left_joystick(32,33,34)
right_joystick(35,36,39)

Chassis_angle_adjust(10)#Default 0
Slight_adjust(0,0)#Default 0,0

while True:
    
    joystick = read_joystick()

    if joystick["JoyY1"] < 50:  # chassis left
        chassis_angle = chassis_angle + 1
        silde_chassisCmd(chassis_angle)

    if joystick["JoyY1"] > 3500:  # chassis right
        chassis_angle = chassis_angle - 1
        silde_chassisCmd(chassis_angle)

    if joystick["JoyX1"] < 50:  # Shoulder down
        shoulder_angle = shoulder_angle + 1
        silde_shoulderCmd(shoulder_angle)
        
    if joystick["JoyX1"] > 3500:  # Shoulder down
        shoulder_angle = shoulder_angle - 1
        silde_shoulderCmd(shoulder_angle)
    
    if joystick["JoyX2"] < 50:  # Shoulder down
        elbow_angle = elbow_angle + 1
        silde_elbowCmd(elbow_angle)
        
    if joystick["JoyX2"] > 3500:  # Shoulder down
        elbow_angle = elbow_angle - 1
        silde_elbowCmd(elbow_angle)
        
    if joystick["JoyY2"] < 50:  # chassis left
        claws_angle = claws_angle - 1
        silde_clawsCmd(claws_angle)

    if joystick["JoyY2"] > 3500:  # chassis right
        claws_angle = claws_angle + 1
        silde_clawsCmd(claws_angle)
            
    JoyStick_Memory()

