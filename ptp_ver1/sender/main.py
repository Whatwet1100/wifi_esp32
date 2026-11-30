import network
import time
import gc
import socket
from machine import Pin
import Hiwonder

# ===================== 硬件引脚 =====================
LED1_PIN = 43
LED2_PIN = 44
BUTTON_PIN = 0

led1 = Pin(LED1_PIN, Pin.OUT)
led2 = Pin(LED2_PIN, Pin.OUT)
button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)

signal = "00"
led_on = False
tcp_clients = []

# ===================== AP 热点 =====================
def ap_start():
    ap = network.WLAN(network.AP_IF)
    if ap.active():
        ap.active(False)
        time.sleep_ms(300)
    ap.active(True)
    ap.config(essid='ESP32-S3', password='12345678',
              authmode=network.AUTH_WPA2_PSK)

    timeout = 10
    t0 = time.time()
    while not ap.active():
        if time.time() - t0 > timeout:
            print("AP 启动超时")
            return None
        time.sleep(0.1)

    ip = ap.ifconfig()[0]
    print("AP 启动成功，IP:", ip)
    print("TCP 推送端口：8888")
    return ip

# 广播当前信号给所有已连接客户端
def broadcast(msg):
    global tcp_clients
    dead = []
    for c in tcp_clients:
        try:
            c.send(msg.encode())
        except Exception:
            dead.append(c)
    for c in dead:
        try:
            c.close()
        except:
            pass
        if c in tcp_clients:
            tcp_clients.remove(c)

# ===================== 按钮扫描（沿检测，更新状态） =====================
def scan_button():
    global signal, led_on
    pressed = (button.value() == 0)   # 上拉输入，按下为低电平

    if pressed and not led_on:
        led1.off()                   # 低电平点亮
        led2.off()
        led_on = True
        signal = "01"
        print("按钮按下 -> 01")
    elif (not pressed) and led_on:
        led1.on()
        led2.on()
        led_on = False
        signal = "00"
        print("按钮松开 -> 00")

# ===================== 主逻辑 =====================
def startMain():
    ip = ap_start()
    if ip is None:
        return

    # TCP 推送服务 8888 端口
    addr_tcp = socket.getaddrinfo("0.0.0.0", 8888)[0][-1]
    srv_tcp = socket.socket()
    srv_tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv_tcp.bind(addr_tcp)
    srv_tcp.listen(4)
    srv_tcp.settimeout(0.01)

    gc_cnt = 0
    while True:
        scan_button()
        broadcast(signal)              # 持续广播当前 01/00

        try:
            cl, caddr = srv_tcp.accept()
            print("新 TCP 客户端接入：", caddr)
            tcp_clients.append(cl)
        except OSError:
            pass

        gc_cnt += 1
        if gc_cnt >= 40:
            gc.collect()
            gc_cnt = 0
        time.sleep_ms(25)

Hiwonder.startMain(startMain)

