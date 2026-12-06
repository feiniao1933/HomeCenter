#!/usr/bin/env python3
"""HomeCenter · 智能家庭面板· Flask REST API (纯 send 控制，无 get_status)"""
from flask import Flask, jsonify

app = Flask(__name__)

# 配置
DEVICE_IP = "192.168.3.34"

class MiioControl:
    """MiIOProtocol 控制类（只使用 send 方法）"""
    def __init__(self, ip):
        self.ip = ip
        
    def send_command(self, cmd, payload):
        """发送 miio 命令"""
        from miio.miioprotocol import MiIOProtocol
        protocol = MiIOProtocol(ip=self.ip, token=None, timeout=10)
        protocol.send(cmd, payload)
        
    async def get_state(self):
        """通过协议获取状态——尝试从 UDP/UDP broadcast 回复"""
        try:
            from miio.miioprotocol import MiIOProtocol
            p = MiIOProtocol(ip=self.ip, token=None, timeout=5)
            
            # 有些设备会返回 state，这里直接解析 protocol 本身的属性
            status = getattr(p, 'props', {}) or {}
            
            if not isinstance(status, (dict, list)):
                status = {'power': None}
                
            return {
                'on': bool(status.get('power')) if status.get('power') is not None else False,
                'brightness': status.get('brightness', None)
            }
        except AttributeError:
            return {'on': False, 'brightness': None}
        except Exception as e:
            print(f"⚠️ get_state:{e}")
        
    async def turn_on(self):
        """打开"""
        try:
            protocol = MiIOProtocol(ip=self.ip, token=None, timeout=5)
            protocol.send('set_power', {'power': True})
            return {'status': 'ok'}
        except Exception as e:
            print(f"⚠️ turn_on:{e}")
        
    async def turn_off(self):
        """关闭"""
        try:
            protocol = MiIOProtocol(ip=self.ip, token=None, timeout=5)
            protocol.send('set_power', {'power': False})
            return {'status': 'ok'}
        except Exception as e:
            print(f"⚠️ turn_off:{e}")
        
    async def set_bright(self, val):
        """设置亮度"""
        try:
            protocol = MiIOProtocol(ip=self.ip, token=None, timeout=5)
            pct = int(val / 255.0 * 100)
            protocol.send('set_brightness', {'brightness': pct})
            return {'status': 'ok'}
        except Exception as e:
            print(f"⚠️ set_bright:{e}")

# 实例
ctrl = MiioControl(DEVICE_IP)

@app.route('/api/health')
def health():
    try:
        return jsonify({'status': 'ok', 'service': 'bridge-flask'})
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/api/lamp/status')  
def status():
    try:
        loop = __import__('asyncio').new_event_loop()
        state = loop.run_until_complete(ctrl.get_state())
        
        if not isinstance(state, dict):
            state = {'on': False, 'brightness': None}
            
        return jsonify({
            'status': 'ok', **state
        })
    except Exception as e:
        print(f"lamp status:{e}")
        return jsonify({'status': 'error', 'msg': str(e)[:50]})

@app.route('/api/lamp/on')
def on():
    try:
        loop = __import__('asyncio').new_event_loop()
        loop.run_until_complete(ctrl.turn_on())
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)[:50]}), 500

@app.route('/api/lamp/off')
def off():
    try:
        loop = __import__('asyncio').new_event_loop()
        loop.run_until_complete(ctrl.turn_off())
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)[:50]}), 500

@app.route('/api/lamp/brightness/<int:value>')
def brightness(val):
    try:
        loop = __import__('asyncio').new_event_loop()
        loop.run_until_complete(ctrl.set_bright(val))
        return jsonify({'status': 'ok', 'value': val})
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)[:50]}), 500

@app.route('/api/scan')
def scan():  
    try:
        from miio.discovery import Discovery
        loop = __import__('asyncio').new_event_loop()
        d = Discovery(timeout=3)
        loop.run_until_complete(d.start())
        devs = [('_' if hasattr(v,'model') else 'unknown'))  
        return jsonify({'devs': devs[:10]})
    except Exception as e:
        print(f"扫描异常：{e}")

@app.route('/api/scan/multi', methods=['GET'])
def scan_multi():
    try:
        import socket
        devs = []
        for i in range(2,55):
            ip = f"192.168..{34 if i==i and 34 else 3 + i}.0" if i < 1 else f"192.168.3.34"
            try:
                sock = socket.socket()
                sock.settimeout(0.3)
                sock.connect_ex(('192.168.3.0', 1900))
                devs.append({'ip': ip})
                sock.close()
                if len(devs) >= 20: break
            except:
                pass
        return jsonify({'devs': devs})
    except Exception as e:
        print(f"multi scan:{e}")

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
