from machine import Pin, PWM, ADC
import usocket as socket
import machine
import json
import time
import math
import gc

WuchaPos = 0
left_poss = 0
right_poss = 0

chassis_angle = 90
shoulder_angle = 90
elbow_angle = 90
claws_angle = 90


servo1 = None
servo2 = None
servo3 = None
servo4 = None

mode = 1

limit_z = 1

record = False
    
SERVOMIN = 500
SERVOMAX = 2500

PWMRES_Min = 0
PWMRES_Max = 1023

arm1_length = 11   # Length of arm 1
arm2_length = 7.5  # Lexngth of arm 2 
arm3_length = 17.5  # Length of arm 3

maxStates = 20
stateCount = 0
stateCount1 = 0
stateCount2 = 0
stateCount3 = 0
stateCount4 = 0
stateCount5 = 0
stateCount6 = 0

gc.collect()
class ServoState:
    global pos1,pos2,pos3,pos4
    def __init__(self):
        self.pos1 = 0
        self.pos2 = 0
        self.pos3 = 0
        self.pos4 = 0

states = [ServoState() for _ in range(20)]
states1 = [ServoState() for _ in range(20)]
states2 = [ServoState() for _ in range(20)]
states3 = [ServoState() for _ in range(20)]
states4 = [ServoState() for _ in range(20)]
states5 = [ServoState() for _ in range(20)]
states6 = [ServoState() for _ in range(20)]


class Servo:
    pwm_max = 2500
    pwm_min = 500
    period = 65535  # 0xFFFF
    
    def __init__(self, pin):
        self.pwm = PWM(Pin(pin, Pin.OUT))
        self.pwm.freq(50)
        self.current_angle = None
    
    def set_angle(self, angle):
        angle = max(0, min(180, angle))
        self.current_angle = angle
        high_level_time = (angle / 180) * (self.pwm_max - self.pwm_min) + self.pwm_min 
        duty_cycle_value = int((high_level_time / 20000) * self.period)
        self.pwm.duty_u16(duty_cycle_value)
        
    def read_angle(self):
        return self.current_angle

# 初始化舵机实例
def ARM_init(servo1_pin, servo2_pin, servo3_pin, servo4_pin):
    global servo1, servo2, servo3, servo4
    servo1 = Servo(servo1_pin)
    servo2 = Servo(servo2_pin)
    servo3 = Servo(servo3_pin)
    servo4 = Servo(servo4_pin)
    
    # 将舵机移动到指定角度
    servo1.set_angle(chassis_angle)
    servo2.set_angle(shoulder_angle)
    servo3.set_angle(elbow_angle)
    servo4.set_angle(claws_angle)

def Zero():
    servo1.set_angle(90)
    servo2.set_angle(90)
    servo3.set_angle(90)
    servo4.set_angle(90)
    
def chassis_cmd(angle):
    speed = 20
    angle = max(0, min(180, angle))
    servo1.current_angle = angle
    high_level_time = (angle / 180) * (servo1.pwm_max - servo1.pwm_min) + servo1.pwm_min 
    duty_cycle_value = int((high_level_time / 20000) * servo1.period)
    current_duty_cycle = servo1.pwm.duty_u16()

    for step in range(speed):
        target_duty_cycle = int(current_duty_cycle + (duty_cycle_value - current_duty_cycle) * (step / float(speed)))
        servo1.pwm.duty_u16(target_duty_cycle)
        time.sleep_ms(speed)
        
def shoulder_cmd(angle):
    speed = 20
    angle = max(0, min(180, angle))
    servo2.current_angle = angle
    high_level_time = (angle / 180) * (servo2.pwm_max - servo2.pwm_min) + servo2.pwm_min 
    duty_cycle_value = int((high_level_time / 20000) * servo2.period)
    current_duty_cycle = servo2.pwm.duty_u16()

    for step in range(speed):
        target_duty_cycle = int(current_duty_cycle + (duty_cycle_value - current_duty_cycle) * (step / float(speed)))
        servo2.pwm.duty_u16(target_duty_cycle)
        time.sleep_ms(speed)
        

def elbow_cmd(angle):
    speed = 20
    angle = max(0, min(180, angle))
    servo3.current_angle = angle
    high_level_time = (angle / 180) * (servo3.pwm_max - servo3.pwm_min) + servo3.pwm_min 
    duty_cycle_value = int((high_level_time / 20000) * servo3.period)
    current_duty_cycle = servo3.pwm.duty_u16()

    for step in range(speed):
        target_duty_cycle = int(current_duty_cycle + (duty_cycle_value - current_duty_cycle) * (step / float(speed)))
        servo3.pwm.duty_u16(target_duty_cycle)
        time.sleep_ms(speed)

def claws_cmd(angle):
    speed = 20
    angle = max(90, min(180, angle))
    servo4.current_angle = angle
    high_level_time = (angle / 180) * (servo4.pwm_max - servo4.pwm_min) + servo4.pwm_min 
    duty_cycle_value = int((high_level_time / 20000) * servo4.period)
    current_duty_cycle = servo4.pwm.duty_u16()

    for step in range(speed):
        target_duty_cycle = int(current_duty_cycle + (duty_cycle_value - current_duty_cycle) * (step / float(speed)))
        servo4.pwm.duty_u16(target_duty_cycle)
        time.sleep_ms(speed)
        
#滑块
def silde_chassisCmd(angle):
    global chassis_angle
    if angle > 180:  
        angle = 180
    if angle < 0:   
        angle = 0
    chassis_angle = angle
    servo1.set_angle(chassis_angle)
    
def silde_shoulderCmd(angle):
    global shoulder_angle
    if angle > 180:  
        angle = 180
    if angle < 0:   
        angle = 0
    shoulder_angle = angle
    limitZ(shoulder_angle,elbow_angle)
    if limit_z <= 1:
#         print("c")
        return
    else:
        servo2.set_angle(shoulder_angle)

def silde_elbowCmd(angle):
    global elbow_angle
    if angle > 180:  
        angle = 180
    if angle < 0:   
        angle = 0
    elbow_angle = angle
    limitZ(shoulder_angle,elbow_angle)
    if limit_z <= 1:
#         print("c")
        return
    else:
        servo3.set_angle(elbow_angle)

def silde_clawsCmd(angle):
    global claws_angle
    if angle > 180:  
        angle = 180
    if angle < 90:   
        angle = 90
    claws_angle = angle
    servo4.set_angle(claws_angle)



def limitZ(pos__2, pos__3):
    global limit_z
    angle2 = pos__2
    angle3 = pos__3
    
    # Calculate the radian value of the joint Angle
    rad2 = math.radians(angle2)
    rad3 = math.radians(180 - angle3)

    # Calculate the coordinates of joint 2
    x2 = arm2_length * math.cos(rad2)
    z2 = arm2_length * math.sin(rad2)

    # Calculate the coordinates of the end effector
    x = x2 + arm3_length * math.cos(rad2 + rad3)
    limit_z = z2 + arm3_length * math.sin(rad2 + rad3) + 14

    
def Chassis_angle_adjust(chassis_pos,right_pos,left_pos):
    global WuchaPos,right_poss,left_poss,chassis_angle
    WuchaPos = chassis_pos
    chassis_angle = 90 + WuchaPos
    right_poss = right_pos
    left_poss = left_pos
    
left_key = None
right_key= None
left_X= None
left_Y= None
right_X= None
right_Y= None


def left_joystick(j1x,j1y,j1z):
    global left_key,left_X,left_Y
    gc.collect()
    left_key = Pin(j1z, Pin.IN, Pin.PULL_UP) 

    left_X = ADC(Pin(j1x)) 
    left_X.atten(ADC.ATTN_11DB)
    left_X.width(ADC.WIDTH_12BIT)
            
    left_Y = ADC(Pin(j1y)) 
    left_Y.atten(ADC.ATTN_11DB)
    left_Y.width(ADC.WIDTH_12BIT)


def right_joystick(j2x,j2y,j2z):
    global right_key,right_X,right_Y
    gc.collect()
    right_key = Pin(j2z, Pin.IN, Pin.PULL_UP)

    right_X = ADC(Pin(j2x))
    right_X.atten(ADC.ATTN_11DB)
    right_X.width(ADC.WIDTH_12BIT)

    right_Y = ADC(Pin(j2y))
    right_Y.atten(ADC.ATTN_11DB)
    right_Y.width(ADC.WIDTH_12BIT)

def read_joystick():
    gc.collect()
    time.sleep(0.005)
    return {
        "JoyX1": left_X.read(),
        "JoyY1": left_Y.read(),
        "JoyZ1": left_key.value(),
        "JoyX2": right_X.read(),
        "JoyY2": right_Y.read(),
        "JoyZ2": right_key.value()
    }

def Button_saveState():
    global stateCount
    if stateCount < maxStates:   # Check whether the number of states is smaller than the maximum number
        states[stateCount].pos1 = chassis_angle   # Save state
        states[stateCount].pos2 = shoulder_angle
        states[stateCount].pos3 = elbow_angle
        states[stateCount].pos4 = claws_angle
        stateCount =  stateCount + 1
#             print("State1 saved")
    else:
        print("Cannot save more states")
        
def Button_clearSavedStates():
    global stateCount
    stateCount = 0
#     print("Saved states cleared")

def Button_executeStates():
    for state in range(stateCount):
        chassis_angle = states[state].pos1
        shoulder_angle = states[state].pos2
        elbow_angle = states[state].pos3
        claws_angle = states[state].pos4
        
        chassis_cmd(chassis_angle)
        shoulder_cmd(shoulder_angle)
        elbow_cmd(elbow_angle)
        claws_cmd(claws_angle)
        
longPressThreshold = 3000  # 长按阈值 (毫秒)
leftKeyPressed = False      # 左侧按键状态
rightKeyPressed = False     # 右侧按键状态
longPressHandled = False     # 长按已处理标记
leftKeyPressStartTime = 0   # 左侧按键按下的起始时间
def JoyStick_Memory():
    global leftKeyPressed, leftKeyPressStartTime, longPressHandled,pressDuration,rightKeyPressed
    if left_key.value() == 0:  # 按下时为 LOW
        if not leftKeyPressed:
            # 按下时间被记录
            leftKeyPressStartTime = time.ticks_ms()  # 记录当前时间
            leftKeyPressed = True
        else:
            # 持续按下，检查按压时长
            pressDuration = time.ticks_ms() - leftKeyPressStartTime
            if pressDuration >= longPressThreshold and not longPressHandled:
                print("clearSavedStates")
                Button_clearSavedStates()  # 超过阈值，清除保存的状态
                longPressHandled = True
                time.sleep(0.05)  # 延迟以防抖动

    else:
        # 按键释放
        if leftKeyPressed and (time.ticks_ms() - leftKeyPressStartTime < longPressThreshold):
            print("saveState")
            Button_saveState()
            time.sleep(0.05)  # 延迟以防抖动
        leftKeyPressed = False
        longPressHandled = False

    # 检测右侧按键
    if right_key.value() == 0 and not rightKeyPressed:  # 按下时为 LOW
        print("executeStates")
        Button_executeStates()
        time.sleep(0.05)  # 延迟以防抖动
        rightKeyPressed = True

    # 如果右侧按键被按下，等待释放然后重置旗标
    if right_key.value() != 0 and rightKeyPressed:  # 释放后变为 HIGH
        rightKeyPressed = False  # 重置标志位
    

