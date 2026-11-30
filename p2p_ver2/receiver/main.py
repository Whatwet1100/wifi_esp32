from machine import Pin, PWM
import network
import socket
import time
import gc
gc.disable()

BUZZER_PIN = 46
buzzer = PWM(Pin(BUZZER_PIN))
buzzer.duty(0)
BEEP_FREQ = 1000

WIFI_SSID = "ESP32-S3"
WIFI_PASS = "12345678"
UDP_PORT = 8888

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(WIFI_SSID, WIFI_PASS)
print("等待连接热点...")
while not wlan.isconnected():
    time.sleep_ms(100)
print("已连上，ip:", wlan.ifconfig()[0])

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", UDP_PORT))
sock.settimeout(0.01)

while True:
    try:
        data, addr = sock.recvfrom(10)
        if data == b'1':
            # 按下：持续响
            buzzer.freq(BEEP_FREQ)
            buzzer.duty(512)
            print("收到1 → 蜂鸣开启")
        elif data == b'0':
            # 松开：立刻停
            buzzer.duty(0)
            print("收到0 → 蜂鸣关闭")
    except OSError:
        pass
