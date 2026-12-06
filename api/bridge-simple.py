#!/usr/bin/env python3
"""HomeCenter · HomeBridge Rest API (简化版)"""
from flask import Flask, jsonify, request
from miio.miioprotocol import MiIOProtocol
import asyncio

app = Flask(__name__)

# 配置
DEVICE_IP = "192.168.3.34"  # 米家台灯 IP
DEVICE_MODEL = "chuangmi.lamp"
TOKEN = None  

# 全局 protocol 实例 (单例模式)
protocol = MiIOProtocol(DEVICE_IP, TOKEN, timeout=5)

@app.route('/api/health', methods=['GET'])
def check_health():
    """检查是否可用"""
    try:
        status = protocol.get_status() or {}
        props = list(status.keys()) if status else []
        return jsonify({'status': 'ok', 'props': props, 'ip': DEVICE_IP})
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/lamp/status', methods=['GET'])
def lamp_status():
    """获取状态 (on/brightness)"""
    try:
        status = protocol.get_status() or dict(status) if hasattr(protocol, 'status') else {}
        
        # 尝试多种方式获取状态
        on_state = status.get('power') or status.get('on') or False
        brightness = status.get('brightness')
        
        return jsonify({
            'status': 'ok',
            'power': bool(on_state) if on_state is not None else None,
            'brightness': brightness,
            'model': DEVICE_MODEL
        })
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/lamp/on', methods=['GET','POST'])
def turn_on():
    """打开台灯"""
    try:
        protocol.send('set_power', {'power': True})
        return jsonify({'status': 'ok', 'action': 'on'})
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/lamp/off', methods=['GET','POST'])
def turn_off():
    """关闭台灯"""
    try:
        protocol.send('set_power', {'power': False})
        return jsonify({'status': 'ok', 'action': 'off'})
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/lamp/brightness/<int:value>', methods=['GET','POST'])
def change_brightness(value):
    """设置亮度"""
    try:
        brightness_pct = int((value / 255.0) * 100)
        protocol.send('set_brightness', {'brightness': brightness_pct})
        return jsonify({'status': 'ok', 'value': value, 'brightness_pct': brightness_pct})
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/scan', methods=['GET'])  # 新增扫描端点
def scan_discover():
    """扫描局域网设备 (async)"""
    try:
        from miio.discovery import Discovery
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        d = Discovery(timeout=3)
        loop.run_until_complete(d.start())
        
        if d.devices:
            devs = list(d.devices.values())
            dev_list = [{"device": k, "model": v.model} for k, v in d.devices.items()]
            return jsonify({'devices': dev_list, 'count': len(dev_list)})
        
        return jsonify({'devices': [], 'count': 0})
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/lamp/info', methods=['GET'])
def lamp_info():
    """获取设备信息"""
    try:
        status = protocol.get_status() or {}
        has_info = hasattr(protocol, 'info')
        device_id = protocol.device_id if hasattr(protocol, 'device_id') else None
        
        return jsonify({
            'status': 'ok',
            'device_id': device_id,
            'model': DEVICE_MODEL,
            'ip': DEVICE_IP,
            'has_info': has_info
        })
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("HomeCenter · HomeBridge Rest API (HomeKit 兼容)")
    print("=" * 60 + "\n")
    
    # 验证连接
    try:
        status = protocol.get_status() or {}
        if status:
            print(f"✅ 设备连接成功 ({DEVICE_IP})")
            print(f"   Props: {list(status.keys()) if status else []}")
        else:
            print("⚠️ 注意：设备可能返回空状态（需要 token）")
    except Exception as e:
        print(f"⚠️ 初始化警告：{str(e)[:80]}...")
    
    import time
    start = time.time()
    
    app.run(host='127.0.0.1', port=8086, debug=False)
    
    print(f"\n启动耗时：{time.time()-start:.1f}秒")
