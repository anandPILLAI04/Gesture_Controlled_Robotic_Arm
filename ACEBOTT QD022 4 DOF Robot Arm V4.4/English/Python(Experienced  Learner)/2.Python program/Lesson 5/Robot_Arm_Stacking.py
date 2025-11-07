from libs.ACB_ARM import *
import libs.ACB_ARM

# Define the GPIO pin numbers connected to different parts of the robotic arm
chassis_pin = 5    # Chassis control pin
shoulder_pin = 16  # Shoulder control pin
elbow_pin = 17     # Elbow control pin
claws_pin = 18     # Claws control pin
ARM_init(chassis_pin, shoulder_pin, elbow_pin,claws_pin)

left_joystick(32,33,34)
right_joystick(35,36,39)

Chassis_angle_adjust(-10)#Default 0
Slight_adjust(0,0)#Default 0,0


startx = 7
starty = 13
startz = 2
midz = 15 #Height of middle point
endx = -7
endy = 13
endz = 1 #End point coordinates
openAngle = 150
closeAngle = 90
count = 2 #Number of blocks
i = 0


while i<count:
    claws_cmd(openAngle)
    time.sleep(1)
    PtpCmd(startx, starty, startz-i*2)
    time.sleep(1)
    claws_cmd(closeAngle)
    time.sleep(1)
    PtpCmd(startx, starty, midz)
    time.sleep(1)
    PtpCmd(endx, endy, midz)
    time.sleep(1)
    PtpCmd(endx, endy, endz+i*2)
    time.sleep(1)
    claws_cmd(openAngle)
    time.sleep(1)
    PtpCmd(endx, endy, midz)
    time.sleep(1)
    i = i + 1
Zero()

    
      