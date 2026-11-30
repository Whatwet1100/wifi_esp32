from machine import Pin
import network
import time
import socket
import gc
gc.disable()

LED1_PIN = 43
LED2_PIN = 44
BUTTON_PIN = 0

led1 = Pin(LED1_PIN, Pin.OUT)
led2 = Pin(LED2_PIN, Pin.OUT)
button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)

ap = network.WLAN(network.AP_IF)
ap.active(False)
time.sleep_ms(200)
ap.config(essid='ESP32-S3', password='12345678', authmode=network.AUTH_WPA2_PSK)
ap.active(True)
print("AP启动成功")
print("AP IP:", ap.ifconfig()[0])

UDP_PORT = 8888
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

last_sig = b''
while True:
    btn_val = button.value()
    if btn_val == 0:
        led1.off()
        led2.off()
        sig = b'1'
    else:
        led1.on()
        led2.on()
        sig = b'0'

    if sig != last_sig:
        sock.sendto(sig, ("255.255.255.255", UDP_PORT))
        print("send:", sig)
        last_sig = sig

    time.sleep_ms(5)
