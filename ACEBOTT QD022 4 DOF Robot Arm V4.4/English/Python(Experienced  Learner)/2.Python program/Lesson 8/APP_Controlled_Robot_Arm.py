import network
import socket
import select
import time
from machine import Pin, PWM, Timer, ADC
import random
from libs.ACB_ARM import *
import uasyncio as asyncio
import libs.ACB_ARM

val = 0

PTP_X = 0
PTP_Y = 0
PTP_Z = 0

ssid = "Robot_Arm"       # Set WIFI name
password = "12345678"    # Set WIFI password

http_port = 80           # Setting the HTTP server port

http_server = None
clients = []

def setup():
    global tcp_server, http_server
    ARM_init(5, 16, 17, 18)
    left_joystick(32,33,34)
    right_joystick(35,36,39)
    
    wifi = network.WLAN(network.AP_IF)
    wifi.active(True)
    wifi.config(essid=ssid, password=password, max_clients=5)
    print("Ready! Use 'http://{}' to connect".format(wifi.ifconfig()[0]))
    time.sleep(0.1)
    
    http_server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    http_server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    http_server.bind(('0.0.0.0', http_port))
    http_server.listen(1)

def parse_query_string(query):
    global val, chassis_angle, shoulder_angle, elbow_angle, claws_angle, PTP_X, PTP_Y, PTP_Z
    variables = {}
    
    for param in query.split('&'):
        if '=' in param:
            key, value = param.split('=', 1)
            variables[key] = value
            
            if key in ['val', 's1', 's2', 's3', 's4']:
                # Convert and store only once to avoid redundancy
                if key == 'val':
                    val = int(value)
                elif key == 's1':
                    PTP_X = int(value)
                elif key == 's2':
                    PTP_Y = int(value)
                elif key == 's3':
                    PTP_Z = int(value)
                # Store angles
                if key == 's4':
                    claws_angle = int(value)
            # Additional debug can be useful
            print(variables)    
    return variables


def handle_http_connection(client):

    request = b''
    
    # Read the client requests in a loop until all the data has been received
    while True:
        part = client.recv(1024)
        time.sleep(0.01)
        request += part
        if len(part) < 1024:
            break
    request_str = request.decode('utf-8')
    
    if request_str.startswith('GET'):
        parts = request_str.split(' ', 2)
        
        if len(parts) < 2:
            raise ValueError("The request format is invalid.")

        _, path = parts[:2]

        if '?' in path:
            endpoint, query = path.split('?')
        else:
            endpoint = path
            query = ""

        if endpoint == '/control':
            variables = parse_query_string(query)
            val = variables.get('val')
            val = int(val)
            vals = int(val)
            if val is None:
                # When handling cases without the val parameter, a 404 or error message can be returned
                response = "HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\n\r\n"
                client.send(response.encode('utf-8'))
                return  # Finish processing
            if vals == 31 or vals == 35:
                response_data = "1"
#                 print(response_data).
                
                response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                client.send(response.encode('utf-8'))
            
            if vals == 40 or vals ==41:
                if libs.ACB_ARM.stateCount1 == 0:
                    response_data = "0"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
                else:
                    
                    response_data = "1"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
                    
                    
            if vals == 42:
                if libs.ACB_ARM.stateCount2 == 0:
                    response_data = "0"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
                else:
                    
                    response_data = "1"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
            
            if vals == 43:
                if libs.ACB_ARM.stateCount3 == 0:
                    response_data = "0"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
                else:
                    
                    response_data = "1"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
            
            if vals == 44:
                if libs.ACB_ARM.stateCount4 == 0:
                    response_data = "0"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
                else:
                    
                    response_data = "1"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
            
            if vals == 45:
                if libs.ACB_ARM.stateCount5 == 0:
                    response_data = "0"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
                else:
                    
                    response_data = "1"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
            
            if vals == 46:
                if libs.ACB_ARM.stateCount6 == 0:
                    response_data = "0"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))
                else:
                    
                    response_data = "1"
                    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_data)}\r\n\r\n{response_data}"
                    client.send(response.encode('utf-8'))


setup()

while True:
    try:
        global mode
        ready = select.select([http_server], [], [], 0.00001)
        if ready[0]:
            if http_server in ready[0]:
                client, _ = http_server.accept()
                handle_http_connection(client)
                client.close()
        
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
        
        if val == 21:
            chassis_cmd(chassis_angle)
            val = 3
        elif val == 22:
            shoulder_cmd(shoulder_angle)
            shoulder_angle = shoulder_angle
            val = 3
        elif val == 23:
            elbow_cmd(elbow_angle)
            val = 3
        elif val == 24:
            claws_cmd(claws_angle)
            val = 3

        
        elif val == 25:
            silde_chassisCmd(chassis_angle)
            val = 3
        elif val == 26:
            silde_shoulderCmd(shoulder_angle)
            val = 3
        elif val == 27:
            silde_elbowCmd(elbow_angle)
            val = 3
        elif val == 28:
            silde_clawsCmd(claws_angle)
            val = 3

        elif val == 31 and record:
            saveState()
            val = 3
        elif val == 32:
            record = True
        elif val == 33:
            record = False
        elif val == 34 and record==False:
            executeStates()
            val = 3
        elif val == 55 and record==False:
            executeStates()
        elif val == 35 and record:
            clearSavedStates()
            val = 3
        
        elif val == 41:
            libs.ACB_ARM.mode = 1
            val = 3
        elif val == 42:
            libs.ACB_ARM.mode = 2
        elif val == 43:
            libs.ACB_ARM.mode = 3
        elif val == 44:
            libs.ACB_ARM.mode = 4
        elif val == 45:
            libs.ACB_ARM.mode = 5
        elif val == 46:
            libs.ACB_ARM.mode = 6
        
        elif val == 60:
            Zero()
            val = 3
        
        elif val == 54:
            PtpCmd(PTP_X,PTP_Y,PTP_Z)
            val = 3
    except Exception as e:
        print("Loop error:", e)
        time.sleep(1)  # Prevent rapid restarts
    


