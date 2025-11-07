from libs.ACB_ARM import *
# Define the GPIO pin numbers connected to different parts of the Biped robot
Chassis = 5     
Shoulder = 16   
Elbow = 17  
Claws = 18

# Initialize the robot  arm with the specified pins
ARM_init(Chassis, Shoulder, Elbow, Claws)

chassis_angle = 90
shoulder_angle = 90
elbow_angle = 90
claws_angle = 90