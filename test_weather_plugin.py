import asyncio
import aiohttp

async def test_weather_api_error_handling(api_key):
    """测试天气API错误处理逻辑"""
    city = "北京"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=zh_cn"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                print(f"API密钥: {api_key}")
                print(f"响应状态码: {response.status}")
                print(f"响应文本: {await response.text()}")
                print()
                return response.status
    except aiohttp.ClientError as e:
        print(f"API密钥: {api_key}")
        print(f"客户端错误: {str(e)}")
        print()
        return str(e)
    except Exception as e:
        print(f"API密钥: {api_key}")
        print(f"意外错误: {str(e)}")
        print()
        return str(e)

# 测试不同的API密钥情况
async def main():
    print("测试天气API错误处理逻辑...")
    print()
    
    # 测试1: 无效的API密钥
    await test_weather_api_error_handling("your_api_key_here")
    
    # 测试2: 错误的API密钥
    await test_weather_api_error_handling("invalid_api_key")
    
    # 测试3: 空API密钥
    await test_weather_api_error_handling("")
    
    print("测试完成！")

if __name__ == "__main__":
    asyncio.run(main())