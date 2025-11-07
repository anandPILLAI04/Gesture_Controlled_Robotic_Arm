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

Chassis_angle_adjust(10) #Default 0
Slight_adjust(0,0) #Default 0,0

while True:
    # Prompt the user to input X, Y, Z coordinates
    user_input = input("Enter X\Y\Z\claws_angle: ")
    
    # Split the input string into separate components (X, Y, Z, claws_angle)
    position = user_input.split()

    # Check if the input contains exactly three values (X, Y, Z, claws_angle)
    if len(position) == 4:
        # Convert the input values to integers
        X, Y, Z, claws_angle = map(int, position)
        # Check if any of the angle values exceed 180 degrees (invalid input)
        if claws_angle > 180 :
            print("Error: One or more angles exceed degrees. Please try again.")  # Print error message
            continue  # Skip the rest of the loop and ask the user to enter the angles again
        # Check if any angle value is less than 0 or the claws angle is below 90 degrees (invalid input)
        if claws_angle < 90 :
            print("Error: One or more angles exceed degrees. Please try again.")  # Print error message
            continue  # Skip the rest of the loop and ask the user to enter the angles again
        # Print the coordinates to confirm user input
        print("X =", X)
        print("Y =", Y)
        print("Z =", Z)
        print("claws_angle =", claws_angle)
        
        # PtpCmd is a function that moves the robotic arm to a specific point (X, Y, Z)
        PtpCmd(X, Y, Z)
        claws_cmd(claws_angle)
    else:
        # If the input does not contain exactly three values, show an error message
        print("Error: Please enter exactly three position values.")

