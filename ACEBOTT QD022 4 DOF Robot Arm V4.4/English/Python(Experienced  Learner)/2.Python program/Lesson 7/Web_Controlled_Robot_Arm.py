import network
import socket
import select
import time
from machine import Pin, PWM, Timer, ADC
import random
from libs.ACB_ARM import *
import libs.ACB_ARM
import gc
import _thread

# Initialize variables for controlling the robotic arm
val = 3
PTP_X = 0
PTP_Y = 0
PTP_Z = 0

# Define the GPIO pin numbers connected to different parts of the robotic arm
chassis_pin = 5    # Chassis control pin
shoulder_pin = 16      # Shoulder control pin
elbow_pin = 17   # Elbow control pin
claws_pin = 18      # Claws control pin

ssid = "Robot_Arm"       # Set WIFI name
password = "12345678"    # Set WIFI password
http_port = 80           # Setting the HTTP server port

http_server = None

gc.collect()

def setup():
    # Initialize the robotic arm with the specified pins
    ARM_init(chassis_pin, shoulder_pin, elbow_pin, claws_pin)
    left_joystick(32,33,34)    # X Y SW
    right_joystick(35,36,39)   # X Y SW
    gc.collect()
# Connect to Wi-Fi
def connect():
    gc.collect()
    wifi = network.WLAN(network.AP_IF)
    wifi.active(True)
    wifi.config(essid=ssid, password=password, max_clients=5,authmode=network.AUTH_WPA2_PSK)
    print("Ready! Use 'http://{}' to connect".format(wifi.ifconfig()[0]))
    time.sleep(0.1)
    gc.collect()


# Handle client requests
def handle_client(connection):
    global val
    gc.collect()
    try: 
        query_params = connection.recv(1024).decode('utf-8')
        response = 'HTTP/1.1 404 Not Found\n\nPage not found'
            
        if 'GET /control' in query_params:
             # Parse query parameters
            params = query_params.split(' ')[1].split('?')
            if len(params) > 1:
                query_str = params[1]
                query_params = dict(param.split('=') for param in query_str.split('&'))
                val = int(query_params.get('val', val))
#                 print(val)
                
                if val:
                    
                    handle_control(query_params)
                    gc.collect()
                # Construct response
                response = 'HTTP/1.1 200 OK\nContent-Type: text/html\n\n<html><body>Control Command Received</body></html>'
            else:
                response = 'HTTP/1.1 400 Bad query_params\n\nInvalid query_params'
        
        gc.collect()
        if 'GET /' in query_params:
            response = '''HTTP/1.1 200 OK
Content-Type: text/html

<!DOCTYPE html>
<html>
      <head>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width,initial-scale=1">
          <title>QD022 ESP32 Web Controlled Robot Arm</title>
          <style>
            html {
              touch-action:none;

              touch-action:pan-y;
            }

            body {
              -webkit-user-select: none;
              -moz-user-select: none;
              -ms-user-select: none;
              user-select: none;
              
            }

            input[type=range] {
                -webkit-appearance: none;
                width: 80%;
                height: 10px;
                background: #ccc;
                cursor: pointer;
                margin: 10px;
            }

            input[type=range]::-webkit-slider-thumb {
                -webkit-appearance: none;
                width: 20px;
                height: 20px;
                background: #ff3034;
                cursor: pointer;
                border-radius: 50%;
            }

              *{
                  padding: 0; margin: 0;
                  font-family:monospace;
              }

              *{  
                  -webkit-touch-callout:none;  
                  -webkit-user-select:none;  
                  -khtml-user-select:none;  
                  -moz-user-select:none;  
                  -ms-user-select:none;  
                  user-select:none;  
              }

          canvas {
          margin: auto;
          display: block;

          }
          .tITULO{
              text-align: center;
              color: rgb(97, 97, 97);
              
          }
          .LINK{
              color: red;
              width: 60px;
              margin: auto;
              display: block;
              font-size: 14px;
          }
          .cont_flex{
              margin: 20px auto 20px;
              width: 70%;
              max-width: 400px;
              display: flex;
              flex-wrap: wrap;
              justify-content: space-around;
          }
          .cont_flex button{
              width: 80px;
              height: 35px;
              border: none;
              background-color: blue;
              border-radius: 10px;
              color: white;

          }
          .cont_flex button:active{
              background-color: green;
          }

          .cont_flex1{
              margin: 20px auto 20px;
              width: 70%;
              max-width: 400px;
              display: flex;
              flex-wrap: wrap;
              justify-content: space-around;
          }
          .cont_flex1 button{
              width: 55px;
              height: 38px;
              border: none;
              background-color: blue;
              border-radius: 10px;
              color: white;

          }
          .cont_flex1 button:active{
              background-color: green;
          }

          .cont_flex3 {
            display: flex;
            flex-direction: column;
            align-items: center;
          }
          .slider_container {
            padding-top: 5px; 
          }

          .slider_container1 {
              padding-left: 10px; 
          }

          .cont_flex_hua {
              margin: 20px auto 20px;
              width: 85%;
              max-width: 1000px;
              display: flex;
              flex-wrap: wrap;
              justify-content: space-around;
          }
          .cont_flex_hua p {
              flex: 0 0 auto; 
              width: 65px; 
              margin: 5px;
              box-sizing: border-box;
              padding-bottom: 3px;
          }
          .cont_flex_hua input {
              flex: 1 1 auto;
              box-sizing: border-box;
          }
          @media screen and (max-width: 600px) {
              .cont_flex_hua .input_wrapper {
                  width: 100%;
              }
          }

          .custom-alert {
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background-color: lightskyblue;
            padding: 20px;
            border: 1px solid gray;
            border-radius: 5px;
            animation: fadeInOut 2s ease-in-out forwards;
            opacity: 0; 
            visibility: hidden; 
            }

          input{-webkit-user-select:auto;} 
          input[type=range]{-webkit-appearance:none;width:300px;height:25px;background:#cecece;cursor:pointer;margin:0}
          input[type=range]:focus{outline:0}
          input[type=range]::-webkit-slider-runnable-track{width:100%;height:2px;cursor:pointer;background:#EFEFEF;border-radius:0;border:0 solid #EFEFEF}
          input[type=range]::-webkit-slider-thumb{border:1px solid rgba (0,0,30,0);height:22px;width:22px;border-radius:50px;background:#ff3034;cursor:pointer;-webkit-appearance:none;margin-top:-10px}

          </style>
      </head>
      <body>


          <div id="customAlert" class="custom-alert">
            <p id="alertText" style="color: white; font-size: 15px;"></p>
          </div>

          <p style="color: black; display: flex; justify-content: center; align-items: center; font-size: 25px;">Robot Arm</p>   

          <div class="cont_flex">     
              <button type="button" id="claw_x" ontouchstart="fetch(document.location.origin+'/control?var=car&val=1');" ontouchend="fetch(document.location.origin+'/control?var=car&val=3');" >Claw<br>Open</button>
          </div>

          <div class="cont_flex">     
              <button type="button" id="turn_x" ontouchstart="fetch(document.location.origin+'/control?var=car&val=4');" ontouchend="fetch(document.location.origin+'/control?var=car&val=3');" >Chassis<br>left</button>
          <!--    <button type="button" id="stop" ontouchstart="fetch(document.location.origin+'/control?var=car&val=10');">Reset</button>    -->
              <button type="button" id="turn_y" ontouchstart="fetch(document.location.origin+'/control?var=car&val=5');" ontouchend="fetch(document.location.origin+'/control?var=car&val=3');" >Chassis<br>right</button>  
          </div>

          <div class="cont_flex">     
              <button type="button" id="claw_y" ontouchstart="fetch(document.location.origin+'/control?var=car&val=2');" ontouchend="fetch(document.location.origin+'/control?var=car&val=3');" >Claw<br>Close</button>
          </div>

          <p><br></p>

          <div class="cont_flex">     
              <button type="button" id="upper_arm_x" ontouchstart="fetch(document.location.origin+'/control?var=car&val=6');" ontouchend="fetch(document.location.origin+'/control?var=car&val=3');" >Shoulder<br>Up</button>
          </div>

          <div class="cont_flex">     
              <button type="button" id="lower_arm_x" ontouchstart="fetch(document.location.origin+'/control?var=car&val=8');" ontouchend="fetch(document.location.origin+'/control?var=car&val=3');" >Elbow<br>Down</button>
          <!--    <button type="button" id="stop" ontouchstart="fetch(document.location.origin+'/control?var=car&val=11');">Reset</button>    -->
              <button type="button" id="lower_arm_y" ontouchstart="fetch(document.location.origin+'/control?var=car&val=9');" ontouchend="fetch(document.location.origin+'/control?var=car&val=3');" >Elbow<br>Up</button>  
          </div>

          <div class="cont_flex">     
              <button type="button" id="upper_arm_y" ontouchstart="fetch(document.location.origin+'/control?var=car&val=7');" ontouchend="fetch(document.location.origin+'/control?var=car&val=3');">Shoulder<br>Down</button>
          </div>

          <p><br></p>

          <p style="color: black; display: flex; justify-content: center; align-items: center; font-size: 25px; padding-bottom: 15px;">Slide Control</p>

          <div style="display: flex; justify-content: center; align-items: center;">

              <p style="color: black;">Claws &nbsp; :</p>
              <input type="range" style="width: 200px;" id="slider4" min="90" max="180" value="90"  ontouchend="sendSliderValue44();" onmousedown="sendSliderValue44();" onchange="updateValue4(this.value);">
                
              <p id="sliderValue4" style="color: black; width: 25px; margin-left: 10px;" >90</p>
              <input type="text" id="inputValue4" onblur="checkEnter4(event)" style="width:80px;" placeholder="Enter Value" title="Enter a number between 90°and 180°">
          </div>

          <div style="display: flex; justify-content: center; align-items: center; padding-top: 10px;" >
              <p style="color: black;">Elbow &nbsp; :</p>
              <input type="range" style="width: 200px;" id="slider3" min="0" max="180" value="90"  ontouchend="sendSliderValue33();" onmouseup="sendSliderValue33();" onchange="updateValue3(this.value);">
              
              <p id="sliderValue3" style="color: black; width: 25px; margin-left: 10px;" >90</p>
              <input type="text" id="inputValue3" onblur="checkEnter3(event)" style="width:80px;" placeholder="Enter Value" title="Enter a number between 0°and 180°">
          </div>

          <div style="display: flex; justify-content: center; align-items: center; padding-top: 10px;">
          <p style="color: black;">Shoulder:</p>
                <input type="range" style="width: 200px;" id="slider2" min="0" max="180" value="90"  ontouchend="sendSliderValue22();" onmousedown="sendSliderValue22();" onchange="updateValue2(this.value);">
                
                <p id="sliderValue2" style="color: black; width: 25px; margin-left: 10px;">90</p>
                <input type="text" id="inputValue2" onblur="checkEnter2(event)" style="width:80px;" placeholder="Enter Value" title="Enter a number between 0°and 180°">
            </div>

          <div style="display: flex; justify-content: center; align-items: center; padding-top: 10px;">
          <p style="color: black;">Chassis :</p>
                <input type="range" style="width: 200px;" id="slider1" min="0" max="180" value="90"  ontouchend="sendSliderValue11();" onmousedown="sendSliderValue11();" onchange="updateValue1(this.value);">
                
                <p id="sliderValue1" style="color: black; width: 25px; margin-left: 10px;">90</p>
                <input type="text" id="inputValue1" onblur="checkEnter1(event)" style="width:80px;" placeholder="Enter Value" title="Enter a number between 0°and 180°">
            </div> 

          <p><br></p>

          <p style="color: black; display: flex; justify-content: center; align-items: center; font-size: 25px;">Custom mode</p>

          <div style="display: flex; justify-content: center; align-items: center; padding-top:8px;">    
            <select id="ModeSelect" onchange="handleModeChange(this.value);">
              <!-- <option value="0">MODE</option> -->
              <option value="1">MODE 1</option>
              <option value="2">MODE 2</option>
              <option value="3">MODE 3</option>
              <option value="4">MODE 4</option>
              <option value="5">MODE 5</option>
              <option value="6">MODE 6</option>
            </select> 
          </div>

          <div class="cont_flex1">    
            
            <button type="button" id="Start_End">Start</button>

            <button type="button" id="Save" onclick="ButtonNote1()">Save</button>

            <button type="button" id="Start" onclick="ButtonNote3()">Run</button>

            <button type="button" id="Repeat" >Repeat<br>Start</button>   <!-- onclick="ButtonNote4()" -->

            <button type="button" id="Reset" onclick="ButtonNote2()">Clear<br>Action</button>  
          </div>

          <p style="color: black; display: flex; justify-content: center; align-items: center; padding-bottom: 15px; font-size: 25px;">Spatial coordinate</p>

          <div style="display: flex; justify-content: center; align-items: center; padding-bottom:10px;"> 
              
              <p style="color: black; margin-right: 3px;">X:</p>
              <input type="text" style="width: 75px; margin-right: 3px;" id="inputX" placeholder="Enter Value" title="Note the value range when entering the X value"> 

              <p style="color: black; margin-right: 3px;">Y:</p>
              <input type="text" style="width: 75px; margin-right: 3px;" id="inputY" placeholder="Enter Value" title="Note the value range when entering the Y value"> 

              <p style="color: black; margin-right: 3px;">Z:</p>
              <input type="text" style="width: 75px; margin-right: 6px;" id="inputZ" placeholder="Enter Value" title="Note the value range when entering the Z value"> 

              <button type="button" id="Commit" style="width:60px; height: 30px;" onclick="sendValueDw()" ontouchend="fetch(document.location.origin+'/control?var=car&val=3');">Confirm</button>

          </div>

          <p style="color: red; display: flex; justify-content: center; align-items: center;  font-size: 15px;">The value of x ranges from -19 to 19.<br>The value of y ranges from 0 to 19.<br>The value of z ranges from 0 to 27.</p>

          <p style="color: red; display: flex; justify-content: center; align-items: center; padding-bottom: 15px; font-size: 15px;">Note: The value range is the point within the sphere.</p>

          <script>

              document.addEventListener('contextmenu', function(e) {
                  e.preventDefault();
              });
              document.addEventListener('selectstart', function(e) {
                  e.preventDefault();
              });
              document.addEventListener('copy', function(e) {
                  e.preventDefault();
              });

              var customAlert = document.getElementById("customAlert");
              var alertText = document.getElementById("alertText");
              function hideAlert() {
                    customAlert.style.opacity = "0";
                    customAlert.style.visibility = "hidden";
                }
              
              var timerArm41;
              document.getElementById("claw_x").addEventListener("mousedown", handleStart41);
              document.getElementById("claw_x").addEventListener("touchstart", handleStart41);
              function handleStart41(event) {
                timerArm41 = setInterval(function() {
                      var sliderValue4 = parseInt(document.getElementById("slider4").value);
                      if (sliderValue4 < 180) {
                          sliderValue4++;
                          updateValue4(sliderValue4);
                          updateSlider4(sliderValue4);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 180 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
                  }, 5); 
              }
              document.getElementById("claw_x").addEventListener("mouseup", handleEnd41);
              document.getElementById("claw_x").addEventListener("touchend", handleEnd41);
              function handleEnd41(event) {
                clearInterval(timerArm41);
                var sliderValue4 = parseInt(document.getElementById("slider4").value);
                if (sliderValue4 < 180) {
                          sliderValue4++;
                          updateValue4(sliderValue4);
                          updateSlider4(sliderValue4);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 180 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
              }

              var timerArm42;
              document.getElementById("claw_y").addEventListener("mousedown", handleStart42);
              document.getElementById("claw_y").addEventListener("touchstart", handleStart42);
              function handleStart42(event) {
                timerArm42 = setInterval(function() {
                      var sliderValue4 = parseInt(document.getElementById("slider4").value);
                      if (sliderValue4 > 90) {
                          sliderValue4--;
                          updateValue4(sliderValue4);
                          updateSlider4(sliderValue4);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 90 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
                  }, 5); 
              }
              document.getElementById("claw_y").addEventListener("mouseup", handleEnd42);
              document.getElementById("claw_y").addEventListener("touchend", handleEnd42);
              function handleEnd42(event) {
                clearInterval(timerArm42);
                var sliderValue4 = parseInt(document.getElementById("slider4").value);
                      if (sliderValue4 > 90) {
                          sliderValue4--;
                          updateValue4(sliderValue4);
                          updateSlider4(sliderValue4);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 90 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
              }

              var timerArm11;
              document.getElementById("turn_x").addEventListener("mousedown", handleStart11);
              document.getElementById("turn_x").addEventListener("touchstart", handleStart11);
              function handleStart11(event) {
                timerArm11 = setInterval(function() {
                      var sliderValue1 = parseInt(document.getElementById("slider1").value);
                      if (sliderValue1 < 180) {
                          sliderValue1++;
                          updateValue1(sliderValue1);
                          updateSlider1(sliderValue1);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 180 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
                  }, 5); 
              }
              document.getElementById("turn_x").addEventListener("mouseup", handleEnd11);
              document.getElementById("turn_x").addEventListener("touchend", handleEnd11);
              function handleEnd11(event) {
                clearInterval(timerArm11);
                var sliderValue1 = parseInt(document.getElementById("slider1").value);
                      if (sliderValue1 < 180) {
                          sliderValue1++;
                          updateValue1(sliderValue1);
                          updateSlider1(sliderValue1);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 180 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
              }

              var timerArm12;
              document.getElementById("turn_y").addEventListener("mousedown", handleStart12);
              document.getElementById("turn_y").addEventListener("touchstart", handleStart12);
              function handleStart12(event) {
                timerArm12 = setInterval(function() {
                      var sliderValue1 = parseInt(document.getElementById("slider1").value);
                      if (sliderValue1 > 0) {
                          sliderValue1--;
                          updateValue1(sliderValue1);
                          updateSlider1(sliderValue1);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 0 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
                  }, 5); 
              }
              document.getElementById("turn_y").addEventListener("mouseup", handleEnd12);
              document.getElementById("turn_y").addEventListener("touchend", handleEnd12);
              function handleEnd12(event) {
                clearInterval(timerArm12);
                var sliderValue1 = parseInt(document.getElementById("slider1").value);
                      if (sliderValue1 > 0) {
                          sliderValue1--;
                          updateValue1(sliderValue1);
                          updateSlider1(sliderValue1);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 0 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
              }
              
              var timerArm21;
              document.getElementById("upper_arm_x").addEventListener("mousedown", handleStart21);
              document.getElementById("upper_arm_x").addEventListener("touchstart", handleStart21);
              function handleStart21(event) {
                timerArm21 = setInterval(function() {
                      var sliderValue2 = parseInt(document.getElementById("slider2").value);
                      if (sliderValue2 > 0) {
                          sliderValue2--;
                          updateValue2(sliderValue2);
                          updateSlider2(sliderValue2);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 180 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
                  }, 5); 
              }
              document.getElementById("upper_arm_x").addEventListener("mouseup", handleEnd21);
              document.getElementById("upper_arm_x").addEventListener("touchend", handleEnd21);
              function handleEnd21(event) {
                clearInterval(timerArm21);
                var sliderValue2 = parseInt(document.getElementById("slider2").value);
                      if (sliderValue2 > 0) {
                          sliderValue2--;
                          updateValue2(sliderValue2);
                          updateSlider2(sliderValue2);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 180 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
              }

              var timerArm22;
              document.getElementById("upper_arm_y").addEventListener("mousedown", handleStart22);
              document.getElementById("upper_arm_y").addEventListener("touchstart", handleStart22);
              function handleStart22(event) {
                timerArm22 = setInterval(function() {
                      var sliderValue2 = parseInt(document.getElementById("slider2").value);
                      if (sliderValue2 < 180) {
                          sliderValue2++;
                          updateValue2(sliderValue2);
                          updateSlider2(sliderValue2);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 0 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
                  }, 5); 
              }
              document.getElementById("upper_arm_y").addEventListener("mouseup", handleEnd22);
              document.getElementById("upper_arm_y").addEventListener("touchend", handleEnd22);
              function handleEnd22(event) {
                clearInterval(timerArm22);
                var sliderValue2 = parseInt(document.getElementById("slider2").value);
                      if (sliderValue2 < 180) {
                          sliderValue2++;
                          updateValue2(sliderValue2);
                          updateSlider2(sliderValue2);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 0 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
              }

              var timerArm31;
              document.getElementById("lower_arm_x").addEventListener("mousedown", handleStart31);
              document.getElementById("lower_arm_x").addEventListener("touchstart", handleStart31);
              function handleStart31(event) {
                timerArm31 = setInterval(function() {
                      var sliderValue3 = parseInt(document.getElementById("slider3").value);
                      if (sliderValue3 > 0) {
                          sliderValue3--;
                          updateValue3(sliderValue3);
                          updateSlider3(sliderValue3);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 180 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
                  }, 5); 
              }
              document.getElementById("lower_arm_x").addEventListener("mouseup", handleEnd31);
              document.getElementById("lower_arm_x").addEventListener("touchend", handleEnd31);
              function handleEnd31(event) {
                clearInterval(timerArm31);
                var sliderValue3 = parseInt(document.getElementById("slider3").value);
                      if (sliderValue3 > 0) {
                          sliderValue3--;
                          updateValue3(sliderValue3);
                          updateSlider3(sliderValue3);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 180 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
              }

              var timerArm32;
              document.getElementById("lower_arm_y").addEventListener("mousedown", handleStart32);
              document.getElementById("lower_arm_y").addEventListener("touchstart", handleStart32);
              function handleStart32(event) {
                timerArm32 = setInterval(function() {
                      var sliderValue3 = parseInt(document.getElementById("slider3").value);
                      if (sliderValue3 < 180) {
                          sliderValue3++;
                          updateValue3(sliderValue3);
                          updateSlider3(sliderValue3);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 0 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
                  }, 5); 
              }
              document.getElementById("lower_arm_y").addEventListener("mouseup", handleEnd32);
              document.getElementById("lower_arm_y").addEventListener("touchend", handleEnd32);
              function handleEnd32(event) {
                clearInterval(timerArm32);
                var sliderValue3 = parseInt(document.getElementById("slider3").value);
                      if (sliderValue3 < 180) {
                          sliderValue3++;
                          updateValue3(sliderValue3);
                          updateSlider3(sliderValue3);
                      } else {
                        alertText.textContent = "Out of range!The minimum is 0 degrees.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 500);
                      }
              }

              function ButtonNote1(){
                  var startEndButton = document.getElementById("Start_End");
                  if (startEndButton.textContent === "Start") {
                      alertText.textContent = "No start record, please click the Start button.";
                
                  } else {
                      alertText.textContent = "Record success";
                      fetch(document.location.origin+'/control?var=car&val=31');
                      fetch(document.location.origin+'/control?var=car&val=3');
                  }
                  customAlert.style.opacity = "1"; 
                  customAlert.style.visibility = "visible";
                  setTimeout(hideAlert, 500);
              }

              function ButtonNote2(){
                  var startEndButton = document.getElementById("Start_End");
                  if (startEndButton.textContent === "End") {
                      alertText.textContent = "Now in record mode, please exit(End button) this mode and press Reset button again.";
                  } else {
                      alertText.textContent = "Reset success";
                      fetch(document.location.origin+'/control?var=car&val=35');
                      fetch(document.location.origin+'/control?var=car&val=3');
                  }
                  customAlert.style.opacity = "1"; 
                  customAlert.style.visibility = "visible";
                  setTimeout(hideAlert, 1500);
              }

              function ButtonNote3(){
                  var startEndButton = document.getElementById("Start_End");
                  if (startEndButton.textContent === "End") {
                    alertText.textContent = "Now in record mode, please exit(End button) this mode and press Run button again.";
                  } else{
                    alertText.textContent = "Run";
                    fetch(document.location.origin+'/control?var=car&val=34');
                    fetch(document.location.origin+'/control?var=car&val=3');
                  }
                  customAlert.style.opacity = "1"; 
                  customAlert.style.visibility = "visible";
                  setTimeout(hideAlert, 1500);

              }

              function ButtonNote4(){
                  var startEndButton = document.getElementById("Start_End");
                  if (startEndButton.textContent === "End") {
                    alertText.textContent = "Now in record mode, please exit(End button) this mode and press Run button again.";
                  } else{
                    alertText.textContent = "Run";
                    fetch(document.location.origin+'/control?var=car&val=55');
                  }
                  customAlert.style.opacity = "1"; 
                  customAlert.style.visibility = "visible";
                  setTimeout(hideAlert, 1500);
              }
              


              function sendValueDw(){
                var inputValue1 = document.getElementById("inputX").value;
                var inputValue2 = document.getElementById("inputY").value;
                var inputValue3 = document.getElementById("inputZ").value;
                
                if (isNaN(inputValue1) || inputValue1 == "") {
                    alertText.textContent = "Please enter a valid value for X.";
                    customAlert.style.opacity = "1"; 
                    customAlert.style.visibility = "visible";
                    setTimeout(hideAlert, 1500);
                    return; 
                }
                if (isNaN(inputValue2) || inputValue2 == "") {
                    alertText.textContent = "Please enter a valid value for Y.";
                    customAlert.style.opacity = "1"; 
                    customAlert.style.visibility = "visible";
                    setTimeout(hideAlert, 1500);
                    return; 
                }
                if (isNaN(inputValue3) || inputValue3 == "") {
                    alertText.textContent = "Please enter a valid value for Z.";
                    customAlert.style.opacity = "1"; 
                    customAlert.style.visibility = "visible";
                    setTimeout(hideAlert, 1500);
                    return; 
                }

                var xylen = 19;
                var zlen = 27
                
                if ( inputValue1 >xylen || inputValue1 < -xylen || inputValue2 > xylen || inputValue2 < 0 || inputValue3 >zlen || inputValue3 < 0) {
                    alertText.textContent = "Out of range!";
                    customAlert.style.opacity = "1"; 
                    customAlert.style.visibility = "visible";
                    setTimeout(hideAlert, 1500);
                    return; 
                }

                if ( inputValue1 == 0 && inputValue2 == 0 && inputValue3 < 20) {
                    alertText.textContent = "Out of range!";
                    customAlert.style.opacity = "1"; 
                    customAlert.style.visibility = "visible";
                    setTimeout(hideAlert, 1500);
                    return; 
                }
                
                var sphereCenter = [0, 0, 8];
                var radius = 19;
                var distance = Math.sqrt((inputValue1 - sphereCenter[0]) ** 2 + (inputValue2 - sphereCenter[1]) ** 2 + (inputValue3 - sphereCenter[2]) ** 2);
                if (distance > radius) {
                  alertText.textContent = "Out of range!";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 1500);
                        return; 
                }

                
                var radius_min = 8;
                var distance_min = Math.sqrt((inputValue1 - sphereCenter[0]) ** 2 + (inputValue2 - sphereCenter[1]) ** 2 + (inputValue3 - sphereCenter[2]) ** 2);
                if (distance_min < radius_min) {
                  alertText.textContent = "Out of range!";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 1500);
                        return; 
                }


                

                fetch(document.location.origin + '/control?var=car&val=51&ss1=' + inputValue1);
                fetch(document.location.origin + '/control?var=car&val=52&ss2=' + inputValue2);
                fetch(document.location.origin + '/control?var=car&val=53&ss3=' + inputValue3);
                alertText.textContent = "x:" + inputValue1 + ", y:" + inputValue2 + ", z:" + inputValue3;
                fetch(document.location.origin+'/control?var=car&val=54');
                customAlert.style.opacity = "1"; 
                customAlert.style.visibility = "visible";
                setTimeout(hideAlert, 1500);
              }
            

              function handleModeChange(mode) {
                switch(mode) {
                    case '0':
                      fetch(document.location.origin+'/control?var=car&val=40')
                      break;
                    case '1':
                      fetch(document.location.origin+'/control?var=car&val=41')
                      alertText.textContent = "Mode 1";
                      customAlert.style.opacity = "1"; 
                      customAlert.style.visibility = "visible";
                      setTimeout(hideAlert, 1500);
                      break;
                    case '2':
                      fetch(document.location.origin+'/control?var=car&val=42')
                      alertText.textContent = "Mode 2";
                      customAlert.style.opacity = "1"; 
                      customAlert.style.visibility = "visible";
                      setTimeout(hideAlert, 1500);
                      break;
                    case '3':
                      fetch(document.location.origin+'/control?var=car&val=43')
                      alertText.textContent = "Mode 3";
                      customAlert.style.opacity = "1"; 
                      customAlert.style.visibility = "visible";
                      setTimeout(hideAlert, 1500);
                      break;
                    case '4':
                      fetch(document.location.origin+'/control?var=car&val=44')
                      alertText.textContent = "Mode 4";
                      customAlert.style.opacity = "1"; 
                      customAlert.style.visibility = "visible";
                      setTimeout(hideAlert, 1500);
                      break;
                    case '5':
                      fetch(document.location.origin+'/control?var=car&val=45')
                      alertText.textContent = "Mode 5";
                      customAlert.style.opacity = "1"; 
                      customAlert.style.visibility = "visible";
                      setTimeout(hideAlert, 1500);
                      break;
                    case '6':
                      fetch(document.location.origin+'/control?var=car&val=46')
                      alertText.textContent = "Mode 6";
                      customAlert.style.opacity = "1"; 
                      customAlert.style.visibility = "visible";
                      setTimeout(hideAlert, 1500);
                      break;
                    default:
                      break;
                }
            }

              function updateValue1(value) {
                  document.getElementById("sliderValue1").textContent = value;
              }
              function updateValue2(value) {
                  document.getElementById("sliderValue2").textContent = value;
              }
              function updateValue3(value) {
                  document.getElementById("sliderValue3").textContent = value;
              }
              function updateValue4(value) {
                  document.getElementById("sliderValue4").textContent = value;
              }

              function updateSlider1(value) {
                  var slider = document.getElementById("slider1");
                  slider.value = value;
                  updateValue1(value);
              }
              function checkEnter1(event) {
                 
                      var inputValue = document.getElementById("inputValue1").value;
                      var numericValue = parseInt(inputValue);
                      if (isNaN(numericValue)) {
                          alertText.textContent = "Please enter a number.";
                          customAlert.style.opacity = "1"; 
                          customAlert.style.visibility = "visible";
                          setTimeout(hideAlert, 1000);
                          return;
                      } else if (numericValue < 0 || numericValue >180){
                        alertText.textContent = "Please enter a number between 0°and 180°.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 1000);
                        return;
                      }
                      numericValue = Math.max(0, Math.min(numericValue, 180)); 
                      updateSlider1(numericValue);
                      sendSliderValue1();
                      fetch(document.location.origin+'/control?var=car&val=3');
                  
              }

              function updateSlider2(value) {
                  var slider = document.getElementById("slider2");
                  slider.value = value;
                  updateValue2(value);
              }
              function checkEnter2(event) {
                 
                      var inputValue = document.getElementById("inputValue2").value;
                      var numericValue = parseInt(inputValue);
                      if (isNaN(numericValue)) {
                          alertText.textContent = "Please enter a number.";
                          customAlert.style.opacity = "1"; 
                          customAlert.style.visibility = "visible";
                          setTimeout(hideAlert, 1000);
                          return;
                      } else if (numericValue < 0 || numericValue >180){
                        alertText.textContent = "Please enter a number between 0°and 180°.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 1000);
                        return;
                      }
                      numericValue = Math.max(0, Math.min(numericValue, 180)); 
                      updateSlider2(numericValue);
                      sendSliderValue2();
                      fetch(document.location.origin+'/control?var=car&val=3');
                  
              }

              function updateSlider3(value) {
                  var slider = document.getElementById("slider3");
                  slider.value = value;
                  updateValue3(value);
              }
              function checkEnter3(event) {
                  
                      var inputValue = document.getElementById("inputValue3").value;
                      var numericValue = parseInt(inputValue);
                      if (isNaN(numericValue)) {
                          alertText.textContent = "Please enter a number.";
                          customAlert.style.opacity = "1"; 
                          customAlert.style.visibility = "visible";
                          setTimeout(hideAlert, 1000);
                          return;
                      } else if (numericValue < 0 || numericValue >180){
                        alertText.textContent = "Please enter a number between 0°and 180°.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 1000);
                        return;
                      }
                      numericValue = Math.max(0, Math.min(numericValue, 180)); 
                      updateSlider3(numericValue);
                      sendSliderValue3();
                      fetch(document.location.origin+'/control?var=car&val=3');
                  
              }

              function updateSlider4(value) {
                  var slider = document.getElementById("slider4");
                  slider.value = value;
                  updateValue4(value);
              }
              function checkEnter4(event) {
                  
                      var inputValue = document.getElementById("inputValue4").value;
                      var numericValue = parseInt(inputValue);
                      if (isNaN(numericValue)) {
                          alertText.textContent = "Please enter a number.";
                          customAlert.style.opacity = "1"; 
                          customAlert.style.visibility = "visible";
                          setTimeout(hideAlert, 1000);
                          return;
                      } else if (numericValue < 90 || numericValue >180){
                        alertText.textContent = "Please enter a number between 90°and 180°.";
                        customAlert.style.opacity = "1"; 
                        customAlert.style.visibility = "visible";
                        setTimeout(hideAlert, 1000);
                        return;
                      }
                      numericValue = Math.max(90, Math.min(numericValue, 180)); 
                      updateSlider4(numericValue);
                      sendSliderValue4();
                      fetch(document.location.origin+'/control?var=car&val=3');
                  
              }

            var button = document.getElementById("Start_End");
            var buttonText = ["End", "Start"];
            var currentTextIndex = 0;
            button.addEventListener("click", function() {
              button.textContent = buttonText[currentTextIndex];
              if (button.textContent === "Start") {
                var startV = document.location.origin + "/control?var=car&val=33";
                fetch(startV);
                alertText.textContent = "End record";
                fetch(document.location.origin + "/control?var=car&val=3");
              } else {
                var EndV = document.location.origin + "/control?var=car&val=32";
                fetch(EndV);
                alertText.textContent = "Start recording";
                fetch(document.location.origin + "/control?var=car&val=3");

              }
              customAlert.style.opacity = "1"; 
              customAlert.style.visibility = "visible";
              currentTextIndex = (currentTextIndex + 1) % buttonText.length;
              setTimeout(hideAlert, 1500);
            });

            var button2 = document.getElementById("Repeat");
            var buttonText2 = ["Repeat Stop", "Repeat Start"];
            var currentTextIndex = 0;
            var startEndButton = document.getElementById("Start_End");
            button2.addEventListener("click", function() {
              if (startEndButton.textContent === "End") {
                  alertText.textContent = "Now in record mode, please exit(End button) this mode and press Repeat button again.";
              } else{
                  button2.textContent = buttonText2[currentTextIndex];
                  if (button2.textContent === "Repeat Start") {
                    fetch(document.location.origin + "/control?var=car&val=3");
                    alertText.textContent = "Repeat Stop";
                    button2.style.backgroundColor = "blue"; 
                  } else {
                    var EndV = document.location.origin + "/control?var=car&val=55";
                    fetch(EndV);
                    alertText.textContent = "Repeat Start";
                    button2.style.backgroundColor = "red"; 

                  }
              }
              customAlert.style.opacity = "1"; 
              customAlert.style.visibility = "visible";
              currentTextIndex = (currentTextIndex + 1) % buttonText2.length;
              setTimeout(hideAlert, 1500);
            });

            function sendSliderValue1() {
              var sliderValue1 = document.getElementById("slider1").value;
              var url = document.location.origin + "/control?var=car&val=21&s1=" + sliderValue1;
              fetch(url);
            }

            function sendSliderValue11() {
              var sliderValue1 = document.getElementById("slider1").value;
              var url = document.location.origin + "/control?var=car&val=25&s1=" + sliderValue1;
              fetch(url);
            }

            function sendSliderValue2() {
              var sliderValue2 = document.getElementById("slider2").value;
              var url = document.location.origin + "/control?var=car&val=22&s2=" + sliderValue2;
              fetch(url);
            }

            function sendSliderValue22() {
              var sliderValue2 = document.getElementById("slider2").value;
              var url = document.location.origin + "/control?var=car&val=26&s2=" + sliderValue2;
              fetch(url);
            }

            function sendSliderValue3() {
              var sliderValue3 = document.getElementById("slider3").value;
              var url = document.location.origin + "/control?var=car&val=23&s3=" + sliderValue3;
              fetch(url);
            }

            function sendSliderValue33() {
              var sliderValue3 = document.getElementById("slider3").value;
              var url = document.location.origin + "/control?var=car&val=27&s3=" + sliderValue3;
              fetch(url);
            }

            function sendSliderValue4() {
              var sliderValue4 = document.getElementById("slider4").value;
              var url = document.location.origin + "/control?var=car&val=24&s4=" + sliderValue4;
              fetch(url);
            }

            function sendSliderValue44() {
              var sliderValue4 = document.getElementById("slider4").value;
              var url = document.location.origin + "/control?var=car&val=28&s4=" + sliderValue4;
              fetch(url);
            }

              window.onload = function(){
                  var canvas = document.getElementById("canvas");
                  var ctx = canvas.getContext("2d");

                  ctx.fillStyle = "rgb(255,0,0)";
                  ctx.fillRect(73,25,60,35);
                  ctx.clearRect(78,30,50,25);

                  ctx.fillRect(93,20,20,5);
                  ctx.fillRect(68,35,5,15);
                  ctx.fillRect(133,35,5,15);

                  ctx.beginPath();
                  ctx.arc(92,42,6,0,2*Math.PI,true);
                  ctx.fill();

                  ctx.beginPath();
                  ctx.arc(117,42,6,0,2*Math.PI,true);
                  ctx.fill();

                  ctx.beginPath();
                  ctx.arc(104,100,35,0,Math.PI,true);
                  ctx.fill();

                  ctx.clearRect(50,85,100,20);

              }
          
              document.addEventListener(
              'DOMContentLoaded',function(){
                  function b(B){let C;switch(B.type){case'checkbox':C=B.checked?1:0;break;case'range':case'select-one':C=B.value;break;case'button':case'submit':C='1';break;default:return;}const D=`${c}/control?var=${B.id}&val=${C}`;fetch(D).then(E=>{console.log(`request to ${D} finished, status: ${E.status}`)})}var c=document.location.origin;const e=B=>{B.classList.add('hidden')},f=B=>{B.classList.remove('hidden')},g=B=>{B.classList.add('disabled'),B.disabled=!0},h=B=>{B.classList.remove('disabled'),B.disabled=!1},i=(B,C,D)=>{D=!(null!=D)||D;let E;'checkbox'===B.type?(E=B.checked,C=!!C,B.checked=C):(E=B.value,B.value=C),D&&E!==C?b(B):!D&&('aec'===B.id?C?e(v):f(v):'agc'===B.id?C?(f(t),e(s)):(e(t),f(s)):'awb_gain'===B.id?C?f(x):e(x):'face_recognize'===B.id&&(C?h(n):g(n)))};document.querySelectorAll('.close').forEach(B=>{B.onclick=()=>{e(B.parentNode)}}),fetch(`${c}/status`).then(function(B){return B.json()}).then(function(B){document.querySelectorAll('.default-action').forEach(C=>{i(C,B[C.id],!1)})});const j=document.getElementById('stream'),k=document.getElementById('stream-container'),l=document.getElementById('get-still'),m=document.getElementById('toggle-stream'),n=document.getElementById('face_enroll'),o=document.getElementById('close-stream'),p=()=>{window.stop(),m.innerHTML='Start Stream'},q=()=>{j.src=`${c+':81'}/stream`,f(k),m.innerHTML='Stop Stream'};l.onclick=()=>{p(),j.src=`${c}/capture?_cb=${Date.now()}`,f(k)},o.onclick=()=>{p(),e(k)},m.onclick=()=>{const B='Stop Stream'===m.innerHTML;B?p():q()},n.onclick=()=>{b(n)},document.querySelectorAll('.default-action').forEach(B=>{B.onchange=()=>b(B)});const r=document.getElementById('agc'),s=document.getElementById('agc_gain-group'),t=document.getElementById('gainceiling-group');r.onchange=()=>{b(r),r.checked?(f(t),e(s)):(e(t),f(s))};const u=document.getElementById('aec'),v=document.getElementById('aec_value-group');u.onchange=()=>{b(u),u.checked?e(v):f(v)};const w=document.getElementById('awb_gain'),x=document.getElementById('wb_mode-group');w.onchange=()=>{b(w),w.checked?f(x):e(x)};const y=document.getElementById('face_detect'),z=document.getElementById('face_recognize'),A=document.getElementById('framesize');A.onchange=()=>{b(A),5<A.value&&(i(y,!1),i(z,!1))},y.onchange=()=>{return 5<A.value?(alert('Please select CIF or lower resolution before enabling this feature!'),void i(y,!1)):void(b(y),!y.checked&&(g(n),i(z,!1)))},z.onchange=()=>{return 5<A.value?(alert('Please select CIF or lower resolution before enabling this feature!'),void i(z,!1)):void(b(z),z.checked?(h(n),i(y,!0)):g(n))}});
          

    


          </script>
      </body>
</html>
'''
            gc.collect()
        else:
            response = 'HTTP/1.1 404 Not Found\n\nPage not found'

        connection.sendall(response.encode('utf-8'))
    
    except OSError as e:
        # Capture connection reset errors to prevent program crashes
        print(f"Connection error: {e}")
    
    finally:
        connection.close()
        gc.collect()

def joystick_control():
    global chassis_angle,shoulder_angle,elbow_angle,claws_angle
    while True:
        if val == 3:
            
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
                
            time.sleep_ms(5)
        
        # repeat run
        elif val == 55:
            executeStates()
        
        elif val ==1:
            web_claw_x()
        elif val ==2:
            web_claw_y()
        elif val ==4:
            web_turn_x()
        elif val ==5:
            web_turn_y()
        elif val ==6:
            web_lower_arm_x()
        elif val ==7:
            web_lower_arm_y()
        elif val ==8:
            web_upper_arm_x()
        elif val ==9:
            web_upper_arm_y()
            
        gc.collect()

def handle_control(query_params):
    global PTP_X,PTP_Y,PTP_Z,chassis_angle,shoulder_angle,elbow_angle,claws_angle,val,record
    gc.collect()
    # Update angles based on query parameters
    val = int(query_params.get('val',val))
#     print(val)
    
    chassis_angle = int(query_params.get('s1', chassis_angle))
    shoulder_angle = int(query_params.get('s2', shoulder_angle))
    elbow_angle = int(query_params.get('s3', elbow_angle))
    claws_angle = int(query_params.get('s4', claws_angle))
#     print('chassis_angle: {chassis}, shoulder_angle: {shoulder}, elbow_angle: {elbow}, claws_angle: {claws}'.format(
#         chassis=chassis_angle, shoulder=shoulder_angle, elbow=elbow_angle, claws=claws_angle))

    PTP_X = int(query_params.get('ss1', PTP_X))
    PTP_Y = int(query_params.get('ss2', PTP_Y))
    PTP_Z = int(query_params.get('ss3', PTP_Z))
#     print('PTP_X: {}, PTP_Y: {}, PTP_Z: {}'.format(PTP_X, PTP_Y, PTP_Z))
    
    
    
    if val == 21:
        chassis_cmd(chassis_angle)
        val = 3
    elif val == 22:
        shoulder_cmd(shoulder_angle)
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
        pass
    elif val == 35 and record==False:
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
    
    gc.collect()
    
    

# start server
def start_server():
    server_socket = None
    port = 80  # port
    max_retries = 5  # reconnect count
    retries = 0
    delay = 2  # retry delay

    while retries < max_retries:
        try:
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # create socket
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # set port
            server_socket.bind(('0.0.0.0', port))  # Bind to po+rt
            server_socket.listen(5)  # listen port
            print(f"Server is listening on port {port}")
            break 
        except OSError as e:
            if e.errno == 98:  # EADDRINUSE
                print(f"Port {port} is already in use. Retrying in {delay} seconds...")
                retries += 1
                time.sleep(delay)  # retry
            else:
                print(f"Error: {e}")
                break  # error
        except Exception as e:
            print(f"Unexpected error: {e}")
            break

    else:
        print("Failed to bind to port after several attempts.")
        return None

    while True:
        try:
            conn, addr = server_socket.accept()  # Accept client connection 
            handle_client(conn)
            
        except Exception as e:
            print(f"Error while handling connection: {e}")
            break

    if server_socket:
        server_socket.close()  # close socket
        gc.collect()
            
if __name__ == '__main__':
    setup()
    connect()  # connect wifi
    _thread.start_new_thread(joystick_control, ())
    start_server()  # start HTTP server


