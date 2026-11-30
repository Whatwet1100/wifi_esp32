import network
import time
import gc
import Hiwonder

def start_ap():
    # 先关闭已经打开的AP，释放资源
    ap = network.WLAN(network.AP_IF)
    if ap.active():
        ap.active(False)
        time.sleep_ms(300)

    ap.active(True)
    # 配置热点：SSID ESP32‑S3，密码12345678 WPA2‑PSK
    ap.config(essid='ESP32-S3', password='12345678', authmode=network.AUTH_WPA2_PSK)

    print("Starting WiFi AP mode...")
    print("SSID: ESP32-S3")
    print("Password: 12345678")
    print("Security: WPA2-PSK")

    # 等待AP硬件激活完成
    timeout = 10
    start = time.time()
    while not ap.active():
        if time.time() - start > timeout:
            print("AP activate timeout error!")
            return
        time.sleep(0.1)

    ip_info = ap.ifconfig()
    print("AP started successfully!")
    print("AP IP address:", ip_info[0])
    print("Gateway:", ip_info[1])
    print("Waiting for devices to connect...\n")

    print("⚠️注意：本固件AP模式无法直接获取WiFi层设备接入事件，需要启动TCP服务端，客户端连接socket才能感知设备上线/下线")

    while True:
        gc.collect()
        # !!!重要：ap.isconnected() 在AP模式不能判断有无手机连接，该API仅STA模式有效
        # MicroPython ESP32 没有API读取AP已连接station列表
        time.sleep(2)

def startMain():
    try:
        start_ap()
    except Exception as e:
        print(f"AP run error: {e}")

Hiwonder.startMain(startMain)
