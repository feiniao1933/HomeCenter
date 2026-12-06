#!/usr/bin/env node
/*
 * HomeCenter · Mi Home Bridge
 * HomeBridge 中转脚本：直接 miio 命令 ←→ HAP API
 */

const { device, MiIO } = require('miio');
const http = require('http');
const axios = require('axios');

// =====================================
// 配置
// =====================================
const HOST = 'localhost';
const PORT = 8085;  // HomeBridge API 端口 (默认)

const DEVICE_IP = '192.168.3.34';  // 台灯 IP（可配置）
const TOKEN = null;  // 用 token 或省略 (LAN discovery)
const DEVICE_MODEL = 'chuangmi.lamp';  // 米家台灯 model_id

// =====================================
// 创建 miio 连接
// =====================================
let miIO;

async function initMiIO() {
    try {
        if (TOKEN) {
            miIO = new MiIO(DEVICE_IP, TOKEN, DEVICE_MODEL);
        } else {
            // 尝试 LAN discovery（无 token）
            const discovered = await device.discover(DEVICE_IP, 5000);
            if (discovered.length > 0) {
                console.log('✅ 发现设备:', discovered[0]);
                miIO = new MiIO(DEVICE_IP, null, DEVICE_MODEL);
            } else {
                // 直接用 IP 连接
                console.log('✅ 直接连接:', DEVICE_IP);
                miIO = new Miio(new MiIOProtocol(DEVICE_IP, 1900));
            }
        }
        return true;
    } catch (e) {
        console.error('❌ 初始化失败:', e.message);
        return false;
    }
}

// =====================================
// HTTP API - HAP 兼容端点
// =====================================
const server = http.createServer(async (req, res) => {
    if (req.method === 'OPTIONS') {
        res.writeHead(200, {
            'Access-Control-Allow-Origin': '*',
            'Content-Type': 'text/plain'
        });
        res.end();
        return;
    }

    if (!apiRoutes[(req.url || '/')]) {
        res.writeHead(404);
        res.end('Not found');
        return;
    }

    try {
        const result = await apiRoutes[req.url](req, req.body || {});
        console.log('[Bridge]', req.url, '::', JSON.stringify(result));
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify(result));
    } catch (e) {
        console.error('[Bridge] Error:', e.message);
        res.writeHead(500);
        res.end(JSON.stringify({ error: e.message }));
    }
});

// API Routes (HomeKit/HAP 兼容或 REST)
const apiRoutes = {
    '/lamp/status': async () => {
        try {
            const props = await miIO.get_prop(['power', 'brightness']);
            return {
                status: true,
                power: props[0],
                brightness: props[1]
            };
        } catch (e) {
            return { status: false, error: e.message };
        }
    },

    '/lamp/on': async () => {
        // Turn on - HomeKit 兼容
        await miIO.send('set_power', { power: true });
        return { success: true, action: 'on' };
    },

    '/lamp/off': async () => {
        // Turn off
        await miIO.send('set_power', { power: false });
        return { success: true, action: 'off' };
    },

    '/lamp/brightness': async ({ brightness }) => {
        // Set brightness (0-100 or 0-255)
        const value = parseInt(brightness);
        if (value < 0 || value > 255) {
            return { success: false, error: 'brightness must be 0-255' };
        }
        await miIO.send('set_brightness', { brightness: value });
        return { success: true, brightness: value };
    },

    '/device/info': async () => {
        // HomeBridge plugin info
        return {
            device_id: 'lamp_001',
            model: DEVICE_MODEL,
            ip: DEVICE_IP
        };
    },

    '/health': async () => {
        // Health check
        return {
            bridge: 'on',
            miio_connected: true,
            devices: [DEVICE_IP]
        };
    }
};

// =====================================
// 启动
// =====================================
async function start() {
    console.log('='.repeat(60));
    console.log('HomeCenter · Mi Home Bridge');
    console.log('启动 HomeBridge 中转服务...');
    console.log('='.repeat(60));

    await initMiIO();
    
    if (miIO) {
        server.listen(PORT, HOST, () => {
            console.log(`\n✅ HTTP API running at http://${HOST}:${PORT}`);
            console.log('\n可用端点:');
            console.log('  GET  /health     - 健康检查');
            console.log('  GET  /device/info - 设备信息');
            console.log('  GET  /lamp/status - 获取状态 (on/brightness)');
            console.log('  POST /lamp/on    - 打开台灯');
            console.log('  POST /lamp/off   - 关闭台灯');
            console.log('  POST /lamp/brightness - 设置亮度 (0-255)');
        });
    } else {
        console.error('无法连接到米家设备，请检查 IP/Token/防火墙');
    }
}

start().catch(console.error);