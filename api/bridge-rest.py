#!/usr/bin/env python3
"""
HomeCenter · 台灯桥接 REST API (直接 miio)
=====================================
不使用 HomeBridge，直接暴露 Flask HTTP API
通过 miioprotocol 直接控制米家台灯
"""
from flask import Flask, jsonify, request
from miio.miioprotocol import MiIOProtocol

app = Flask(__name__)

# =====================================
# 配置
# =====================================
DEVICE_IP = "192.168.3.34"  # 台灯 IP (米家 App 已验证)
DEVICE_MODEL = "chuangmi.lamp"  # 模型类型
TOKEN = None  # LAN 模式不需要

# 创建 miioprotocol connection
def get_device():
    """返回 MiIOProtocol 实例"""
    return MiIOProtocol(DEVICE_IP, TOKEN, timeout=5)

# 设备初始化 (用于 Flask routes)
device = get_device()
def health():
    """检查 bridge 健康状态"""
    try:
        status = device.get_status() or {}
        return jsonify({
            'status': 'ok',
            'ip': DEVICE_IP,
            'model': DEVICE_MODEL,
            'connected': True
        })
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/lamp/status', methods=['GET'])
def lamp_status():
    """获取台灯状态 (on/brightness)"""
    try:
        status_info = device.get_status() or {}
        
        if isinstance(status_info, dict):
            power = status_info.get('power') or status_info.get('on') or False
            brightness = status_info.get('brightness')
            props = status_info
        else:
            return jsonify({'status': 'error', 'msg': 'unexpected status format'})
        
        return jsonify({
            'status': 'ok',
            'power': bool(power) if power is not None else None,
            'brightness': brightness,
            'model': DEVICE_MODEL
        })
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/lamp/on', methods=['GET','POST'])
def lamp_on():
    """打开台灯"""
    try:
        device.send('set_power', {'power': True})
        
        return jsonify({
            'status': 'ok',
            'action': 'on',
            'message': '台灯已打开'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/lamp/off', methods=['GET','POST'])
def lamp_off():
    """关闭台灯"""
    try:
        device.send('set_power', {'power': False})
        
        return jsonify({
            'status': 'ok',
            'action': 'off',
            'message': '台灯已关闭'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/lamp/brightness/<int:value>', methods=['GET','POST'])
def set_brightness(value):
    """设置亮度 (value: 0-255)"""
    try:
        # miio set_brightness 需要百分制或绝对值
        brightness_percent = int((value / 255.0) * 100)
        
        device.send('set_brightness', {'brightness': brightness_percent})
        
        return jsonify({
            'status': 'ok',
            'action': 'brightness',
            'value': value,
            'message': f'亮度已设置为 {value} (0-255)'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("HomeCenter · 台灯桥接 REST API")
    print("=" * 60)
    
    # 验证连接
    try:
        status = device.get_status() or {}
        if status:
            print(f"✅ 设备连接成功 ({DEVICE_IP})")
        else:
            print("⚠️ 注意：设备可能返回空状态（需要 token）")
    except Exception as e:
        print(f"⚠️ 初始化警告：{str(e)[:80]}...")
    
    import time
    start = time.time()
    
    app.run(
        host='127.0.0.1',  # 本机访问 (防火墙安全)
        port=8086,         # API 端口
        debug=False
    )
    
    print(f"\n启动耗时：{time.time()-start:.1f}秒")
