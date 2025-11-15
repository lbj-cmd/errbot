import aiohttp
from errbot import BotPlugin, botcmd

class Weather(BotPlugin):
    """天气插件，用于查询城市天气"""
    
    @botcmd
    async def weather(self, msg, args):
        """查询指定城市的天气
        使用方法: !weather <城市名>
        示例: !weather 北京
        """
        if not args:
            return "请指定要查询天气的城市，例如: !weather 北京"
        
        # 从配置中获取API密钥
        api_key = getattr(self.bot_config, 'WEATHER_API_KEY', None)
        if not api_key or api_key == "your_api_key_here":
            return "天气API密钥未配置，请在config.py中设置WEATHER_API_KEY"
        
        city = args.strip()
        
        try:
            # 异步调用OpenWeatherMap API
            async with aiohttp.ClientSession() as session:
                # 使用OpenWeatherMap的当前天气API
                url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=zh_cn"
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        # 解析天气数据
                        return self._format_weather_response(data)
                    elif response.status == 404:
                        return f"未找到城市: {city}"
                    elif response.status == 401:
                        return "天气API密钥无效，请检查config.py中的WEATHER_API_KEY"
                    else:
                        return f"查询天气失败，错误码: {response.status}"
        except aiohttp.ClientError as e:
            return f"查询天气失败: {str(e)}"
        except Exception as e:
            self.log.exception(f"查询天气时发生意外错误: {str(e)}")
            return "查询天气时发生意外错误，请稍后重试"
    
    def _format_weather_response(self, data):
        """格式化天气响应"""
        city_name = data.get('name', '')
        weather_main = data.get('weather', [{}])[0].get('main', '')
        weather_description = data.get('weather', [{}])[0].get('description', '')
        temperature = data.get('main', {}).get('temp', '')
        feels_like = data.get('main', {}).get('feels_like', '')
        humidity = data.get('main', {}).get('humidity', '')
        wind_speed = data.get('wind', {}).get('speed', '')
        
        # 格式化输出
        response = f"📅 城市: {city_name}\n"
        response += f"🌤️  天气: {weather_main} ({weather_description})\n"
        response += f"🌡️  温度: {temperature}°C\n"
        response += f"😎  体感温度: {feels_like}°C\n"
        response += f"💧  湿度: {humidity}%\n"
        response += f"💨  风速: {wind_speed} m/s"
        
        return response