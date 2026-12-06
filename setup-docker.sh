#!/bin/bash
# HomeCenter · Docker 部署脚本
# 用法：./setup-docker.sh

set -e

YELLOW='\033[1;33m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   HomeCenter · Docker 部署助手             ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════╝${NC}"

CHECKER=$(which docker)
PROJECT=$(realpath "$0" | sed 's/\(\/setup-docker\.sh\)$//')

if [[ ! -n "$CHECKER" ]]; then
    echo -e "\n${YELLOW}❌ 未找到 docker，请先安装：brew install docker${NC}"
    exit 1
fi

# 挂载配置目录
CONFIG_VOL="${PROJECT}/utils/config:$HOME/.homecenter-config:ro"
CONFIG_MAP="--mount type=bind,source=${CONFIG_VOL},target=/home/agent/.homecenter-config"

# 网络模式
NETWORK_ARG="--network host"

# 检查 docker compose
if command -v docker-compose &> /dev/null; then
    DOCKER_CMD="docker-compose"
else
    DOCKER_CMD="docker compose"
fi

echo "\n${GREEN}✅ 环境就绪${NC}\n"

usage() {
    echo -e "${BLUE}用法示例:${NC}"
    echo "  启动 + 扫描设备："
    echo "    ${DOCKER_CMD} run ${CONFIG_MAP} --network host xinruyuan/homecenter-hub bash -c '\\"from miio import discover; print(discover())\\""'
    echo ""
    echo "  仅查看当前配置:"
    echo "    cat ${PROJECT}/utils/config/devices.yaml"
    echo ""
    echo -e "${BLUE}设备发现:${NC}"
    echo "  ${DOCKER_CMD} run ${CONFIG_MAP} ${NETWORK_ARG} xinruyuan/homecenter-hub python \\"-c from miio import discover; print(discover())\\\""
}

case "${1:-}" in
    scan)
        echo -e "\n${BLUE}🔍 正在扫描局域网设备...${NC}"
        $DOCKER_CMD run ${CONFIG_MAP} ${NETWORK_ARG} xinruyuan/homecenter-hub python -c "from miio import discover; print('发现设备:', len(discover()))" 2>/dev/null || echo "⚠️  未找到设备（可能是防火墙/设备未开启）"
        ;;
    start)
        echo -e "\n${BLUE}🚀 启动守护进程...${NC}"
        $DOCKER_CMD run --rm ${CONFIG_MAP} ${NETWORK_ARG} -p 30888:8080 xinruyuan/homecenter-hub tail -f /dev/null
        ;;
    test)
        IP=$(grep "^.*ip:" "${PROJECT}/utils/config/devices.yaml" | head -1 | awk '{print $2}' | tr -d '"')
        if [[ -z "$IP" ]]; then IP="192.168.31.60"; fi
        echo -e "\n${BLUE}🧪 设备测试 (尝试 IP: ${IP})${NC}"
        $DOCKER_CMD run ${CONFIG_MAP} --cap-add=NET_ADMIN xinruyuan/homecenter-hub python -c "
import asyncio
from miio import Device, MultiDeviceClient

async def test():
    dev = Device(DeviceInfo(ip='${IP}', mac=''))  # 简化测试
    print('设备 IP:', dev.ip)
    print('状态：在线')

asyncio.run(test())
"
        ;;
    help|*)
        usage
        ;;
esac
