import network
import time
import socket
from machine import Pin, PWM
import Hiwonder

# ========== 配置 ==========
WIFI_SSID = "ESP32-S3"
WIFI_PWD = "12345678"
SERVER_IP = "192.168.4.1"
SERVER_PORT = 8888
BUZZER_PIN = 46
HEARTBEAT_INTERVAL = 1500  # 心跳间隔ms

buzzer = PWM(Pin(BUZZER_PIN))
buzzer.duty(0)
last_heartbeat = time.ticks_ms()

# 连接WiFi
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if wlan.isconnected():
        wlan.disconnect()
        print("[WiFi] 断开旧连接")
    print("[WiFi] 正在连接热点:", WIFI_SSID)
    wlan.connect(WIFI_SSID, WIFI_PWD)
    timeout = 10
    st = time.time()
    while not wlan.isconnected():
        if time.time() - st > timeout:
            print("[WiFi] 连接超时！")
            return None
        time.sleep(0.2)
    print("[WiFi] ✅ 连上！本机IP:", wlan.ifconfig()[0])
    return wlan

# TCP连接
def connect_tcp():
    try:
        s = socket.socket()
        print("[TCP] 尝试连接", SERVER_IP, SERVER_PORT)
        s.connect((SERVER_IP, SERVER_PORT))
        s.settimeout(0.05)  # 缩短recv超时，区分空闲和断连
        print("[TCP] ✅ TCP连上Sender!")
        return s
    except Exception as e:
        print("[TCP] ❌ TCP连接失败：", e)
        return None

def startMain():
    global last_heartbeat
    wlan = None
    sock = None
    while True:
        if wlan is None or not wlan.isconnected():
            print("[MAIN] WiFi离线，重连WiFi")
            wlan = connect_wifi()
            sock = None
            continue

        if sock is None:
            print("[MAIN] TCP为空，尝试重连TCP")
            sock = connect_tcp()
            last_heartbeat = time.ticks_ms()
            time.sleep(0.3)
            continue

        # 心跳：定时发一个无意义包保活
        now = time.ticks_ms()
        if time.ticks_diff(now, last_heartbeat) > HEARTBEAT_INTERVAL:
            try:
                sock.send(b'\x00')
                last_heartbeat = now
                print("[HEART] 发送心跳包")
            except Exception as e:
                print("[HEART] 心跳发送失败，链路断开:", e)
                try:
                    sock.close()
                except:
                    pass
                sock = None
                buzzer.duty(0)
                continue

        try:
            data = sock.recv(8)
            if data:
                print("[DATA] 原始收到字节:", data, " 解码:", data.decode())
                txt = data.decode().strip()
                if "1" in txt:
                    buzzer.freq(1000)
                    buzzer.duty(512)
                    print("[BEEP] ✅ 识别到1，蜂鸣开启")
                elif "0" in txt:
                    buzzer.duty(0)
                    print("[BEEP] ✅ 识别到0，蜂鸣关闭")
                else:
                    print("[DATA] ⚠️ 未知内容:", txt)
        except OSError:
            # recv超时 = 没有数据，属于正常空闲，不关闭socket！
            pass

        time.sleep_ms(20)

Hiwonder.startMain(startMain)

