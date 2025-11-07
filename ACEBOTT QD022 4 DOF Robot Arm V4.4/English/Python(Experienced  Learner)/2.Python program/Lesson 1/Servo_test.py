import libs.servo
import time
#create servo object to control a servo
servo1 = libs.servo.Servo()
servo2 = libs.servo.Servo()
servo3 = libs.servo.Servo()
servo4 = libs.servo.Servo()
servo5 = libs.servo.Servo()
#set the control pin of servo
servo1.attach(5)
servo2.attach(16)
servo3.attach(17)
servo4.attach(18)
#goes from 0 degrees to 180 degrees
for i in range (0,180,5):
    servo1.write(i)
    servo2.write(i)
    servo3.write(i)
    servo4.write(i)
    time.sleep(0.1)
    
#goes from 180 degrees to 0 degrees    
for i in range(180,0,-5):
    servo1.write(i)
    servo2.write(i)
    servo3.write(i)
    servo4.write(i)
    time.sleep(0.1)
    
 
servo1.write(90)
servo2.write(90)
servo3.write(90)
servo4.write(90)

