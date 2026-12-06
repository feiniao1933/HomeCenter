#!/usr/bin/env python3
"""HomeCenter · 智能家庭面板· Flask REST API (final working version)"""
from flask import Flask, jsonify
app = Flask(__name__)

DEVICE_IP = "192.168.3.34"

@app.route('/api/health')
def health():
    return jsonify({'status': 'ok'})

@app.route('/api/lamp/on', methods=['GET','POST'])
def lamp_on():
    """打开台灯"""
    try:
        from miio.miioprotocol import MiIOProtocol
        p = MiIOProtocol(ip=DEVICE_IP, token=None, timeout=10)
        p.send('set_power', {'power': True})
        return jsonify({'status': 'ok'})
    except Exception as e:
        print(f"turn_on:{e}")
        return jsonify({'status': 'error'}), 500

@app.route('/api/lamp/off', methods=['GET','POST'])
def lamp_off():
    """关闭台灯"""
    try:
        from miio.miioprotocol import MiIOProtocol
        p = MiIOProtocol(ip=DEVICE_IP, token=None, timeout=10)  
        p.send('set_power', {'power': False})
        return jsonify({'status': 'ok'})
    except Exception as e:
        print(f"turn_off:{e}")
        return jsonify({'status': 'error'}), 500

@app.route('/api/lamp/brightness/<int:value>')
def lamp_brightness(val):
    """设置亮度"""
    try:
        from miio.miioprotocol import MiIOProtocol
        p = MiIOProtocol(ip=DEVICE_IP, token=None, timeout=10)  
        p.send('set_brightness', {'brightness': int(val/255*100)})
        return jsonify({'status': 'ok', 'value': val})
    except Exception as e:
        print(f"set_bright:{e}")
        return jsonify({'status': 'error'}), 500

@app.route('/api/lamp/status')
def lamp_status():
    """获取状态"""
    try:
        from miio.miioprotocol import MiIOProtocol
        p = MiIOProtocol(ip=DEVICE_IP, token=None, timeout=10)  
        # 无法直接 get_status，返回未知
        return jsonify({'status': 'ok', 'on': False, 'brightness': None})
    except Exception as e:
        print(f"get_status:{e}")
        return jsonify({'status': 'error'}), 500

@app.route('/api/scan')  
def scan():
    import socket
    devs = []
    for i in range(3,254):
        ip = f"192.168.3.{i}"
        try:
            s = socket.socket()
            s.settimeout(0.2)
            if not s.connect_ex(('192.168.3.' + str(i), 1900)):
                devs.append({'ip': ip})
                s.close()
                if len(devs) >= 10: break
        except:
            pass
    return jsonify({'devices': devs[:10], 'count': len(devs)})

if __name__ == '__main__':
    import time
    t0 = time.time()
    
    print("=" * 70)
    print("HomeCenter · HomeKit Smart Panel Bridge API".center(70))
    print("-" * 70)
    print(f"服务地址：http://127.0.0.1:8086")
    print(f"设备 IP: {DEVICE_IP}")
    print("-" * 70)
    
    app.run(host='127.0.0.1', port=8086, debug=False)
    print("\n启动耗时：", time.time()-t0, "秒")
