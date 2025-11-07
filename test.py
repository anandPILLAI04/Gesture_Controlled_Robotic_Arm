import socket
import time

ESP32_IP = "10.179.138.157"   # your ESP32 IP
ESP32_PORT = 8080

print("[TEST] Connecting to ESP32...")
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(5)

try:
    sock.connect((ESP32_IP, ESP32_PORT))
    print("[TEST] Connected! Starting extended servo movement test...\n")

    def send_command(cmd, repeats=20, delay=0.15):
        for i in range(repeats):
            sock.sendall((cmd + "\n").encode())
            print(f"[SENT] {cmd} ({i+1}/{repeats})")
            time.sleep(delay)
        print(f"[INFO] Finished {cmd} sequence.\n")
        time.sleep(1)  # short rest between sequences

    # Move SHOULDER up and down
    send_command("SHOULDER_INC", repeats=20)  # up
    send_command("SHOULDER_DEC", repeats=20)  # down

    # Move CHASSIS left and right
    send_command("CHASSIS_INC", repeats=30)   # rotate right
    send_command("CHASSIS_DEC", repeats=30)   # rotate left

    print("[TEST] Extended test complete. Closing connection.")
    sock.close()

except Exception as e:
    print(f"[ERROR] Connection failed: {e}")