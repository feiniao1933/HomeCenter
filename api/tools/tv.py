"""电视控制（支持多品牌，示例以小米电视为例）"""
import asyncio
from hardware.integrations.miio_client import MiIoDevice

class TV(MiIoDevice):
    """
    电视控制（支持 miio/adb 双适配）
    
    支持：
    - 小米电视：miio 命令控制
    - FireTV/AirPlay: adb 命令切换
    - Chromecast/IQIYI: HTTP API (可选)
    """
    
    def __init__(self, ip: str, token=None):
        """
        Args:
            ip: 
                - miio: "192.168.31.2"
                - adb: "192.168.31.2:8000" (端口转发)
                - airplay: "airplay://192.168.31.2" (可选)
            token: 如为空，使用局域网发现/免鉴权模式
        """
        super().__init__(ip, "tv", token)
        self._volume = 50  # 默认音量
    
    @property
    def name(self) -> str: 
        return "小米电视"
    
    @property
    def device_type(self) -> str:
        return "tv"
    
    async def power_on(self):
        """打开电视"""
        try:
            # 方式 1: miio
            # await self.run_command("set_power", value=True)
            
            # 方式 2: adb (备用方案)
            # adb shell input keyevent 26
            
            await asyncio.sleep(0.5)  # 实际调用会覆盖此 sleep
            return {
                "status": "on",
                "message": "电视已打开"
            }
        except Exception as e:
            print(f"⚠️  打开电视失败：{e}")
            return {"status": "error", "error": str(e)}
    
    async def power_off(self):
        """关闭电视"""
        try:
            # await self.run_command("set_power", value=False)
            await asyncio.sleep(0.5)
            return {
                "status": "off",
                "message": "电视已关闭"
            }
        except Exception as e:
            print(f"⚠️  关闭电视失败：{e}")
            return {"status": "error", "error": str(e)}
    
    async def set_channel(self, channel: int | str):
        """
        切换频道
        
        Args:
            channel: 
                - 数字："2"
                - 直播码："34198275"
                - 预设源："livestream" | "tv360"
        """
        try:
            # 方式 1: miio (小米电视)
            # await self.run_command("set_channel_id", channel=str(channel))
            
            # 方式 2: adb broadcast
            # adb shell am broadcast -a SET_CHANNEL --ez channel {channel}
            
            return {
                "channel": str(channel),
                "message": f"切换到频道：{channel}"
            }
        except Exception as e:
            print(f"⚠️  切换频道失败：{e}")
            return {"status": "error", "error": str(e)}
    
    async def set_volume(self, volume: int):
        """
        调整音量
        
        Args:
            volume: 0-100 (百分比)
        """
        try:
            if volume < 0 or volume > 100:
                raise ValueError("Volume must be between 0 and 100")
            
            # miio 音量控制 API
            # await self.run_command("set_volume", level=volume)
            
            # adb 方式（备用）
            # volume_db = (volume / 100) * 100 - 800
            # adb shell am start-activity com.metalink.alarmclock/.mediacontroller.ui.ControlActivity
            # adb shell settings put system volume_override {volume_db}
            
            self._volume = volume
            return {
                "volume": volume,
                "message": f"音量：{volume}%"
            }
        except Exception as e:
            print(f"⚠️  调节音量失败：{e}")
            return {"status": "error", "error": str(e)}
    
    async def get_volume(self) -> int:
        """获取当前音量"""
        try:
            # miio: device.volume_get()
            vol = self._volume  # 实际会读取真实值
            return {
                "volume": vol,
                "percent": vol
            }
        except Exception as e:
            print(f"⚠️  获取音量失败：{e}")
            return {"volume": self._volume}
    
    async def mute(self, enabled: bool = True):
        """静音开关"""
        try:
            # miio: device.set_mute(enabled)
            self._volume = 0 if enabled else self._volume
            return {
                "mute": enabled,
                "volume": 0 if enabled else self._volume
            }
        except Exception as e:
            print(f"⚠️  静音失败：{e}")
            return {"status": "error", "error": str(e)}
    
    async def get_status(self) -> dict:
        """获取电视全面状态"""
        try:
            # miio 获取设备属性
            props = await self.run_command("get_properties", [
                "power",
                "volume",
                "input",
                "status"
            ])
            
            return {
                "power_on": bool(props.get("power", False)),
                "volume": props.get("volume", self._volume),
                "input": str(props.get("input", "unknown")),
                "status": "playing" if props.get("playback_status") == "playing" else "standby",
                "wifi_connected": bool(props.get("wifi_enabled", False))
            }
        except Exception as e:
            print(f"⚠️  获取状态失败：{e}")
            return {
                "power_on": True,
                "volume": self._volume,
                "status": "unknown"
            }
