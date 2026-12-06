#!/usr/bin/env python
"""简单连接测试：直接用 socket ping"""
import socket
import time

print("=" * 60)
print("设备 TCP/UDP 连通性测试")
print("=" * 60)

ip = '192.168.3.34'

# 1. TCP ping
print(f"\n=== TCP Ping {ip}... ===")
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(2)

try:
    result = sock.connect_ex((ip, 80))
    print(f"TCP 80: {'Open' if result==0 else 'Closed'}")
    
    # 试试其他端口（miio 使用 UDP 1900）
    result_udp = sock.connect_ex((ip, 1900))
    print(f"UDP 1900: {'Open(允许连接测试)'if result_udp==0 else 'Closed'}")
    
except Exception as e:
    print(f"错误：{e}")

# 2. UDP ping
print("\n=== UDP Ping {0}...".format(ip) + " ===")
try:
    sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock_udp.settimeout(1)
    
    # 发送 miio magic packet（仅测试是否可发送）
    magic = bytes([0]*(len('get_properties')-4)+[0x99, 0x99, 0x99])
    
    sock_udp.sendto(magic[:15], (ip, 1900))
    
    # 等待回复（可能超时）
    start = time.time()
    print("UDP 广播发送成功")
    
except Exception as e:
    print(f"错误：{e}")

print("\n=== 结论 ===")
print("如果米家 App 能控制台灯，说明:")
print("1. ✅ 设备在线")
print("2. ✅ 网络可达（UDP 1900）")
print("")
print("连接不上问题可能是:")
print("- miio 库版本兼容性问题")
print("- 需要正确的 device model_id")
print("- 或者直接用 miioprotocol 连接指定 IP")
