import serial

# Change this to your actual COM port
PORT = "COM4"
BAUD = 115200

try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    print("Connected to", PORT)

    while True:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if line:
            print(line)

except Exception as e:
    print("Error:", e)