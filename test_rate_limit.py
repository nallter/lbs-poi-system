import requests
import time
import datetime

# 目标 API URL
url = "http://localhost:5000/api/pois"

def run_test():
    print(f"开始测试限速: {datetime.datetime.now()}")
    print("目标: 每分钟最多5次请求\n")
    
    # 用于记录结果
    success_count = 0
    limited_count = 0
    
    # 循环发送10次请求
    for i in range(10):
        # 发送请求并记录开始时间
        start_time = time.time()
        response = requests.get(url)
        end_time = time.time()
        
        # 计算请求耗时
        duration = round((end_time - start_time) * 1000, 2)
        
        # 获取当前时间用于显示
        current_time = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
        
        # 检查响应状态
        if response.status_code == 200:
            success_count += 1
            print(f"[{current_time}] 请求 #{i+1}: 成功 (耗时: {duration}ms)")
        elif response.status_code == 429:
            limited_count += 1
            # 提取限速信息
            try:
                error_message = response.json().get("message", "Rate limit exceeded")
            except:
                error_message = response.text or "Rate limit exceeded"
                
            print(f"[{current_time}] 请求 #{i+1}: 被限速! (耗时: {duration}ms)")
            print(f"   错误信息: {error_message}")
            
            # 尝试获取限速头信息
            if 'Retry-After' in response.headers:
                print(f"   需等待: {response.headers['Retry-After']}秒")
        else:
            print(f"[{current_time}] 请求 #{i+1}: 意外响应 {response.status_code} (耗时: {duration}ms)")
        
        # 短暂暂停，避免请求太快导致网络问题
        time.sleep(0.2)
    
    print(f"\n测试完成: {datetime.datetime.now()}")
    print(f"成功请求: {success_count}, 被限速请求: {limited_count}")
    
    # 测试完成后，等待60秒再发一次请求验证限速是否重置
    if limited_count > 0:
        print("\n等待60秒后再次测试限速重置...")
        time.sleep(60)
        response = requests.get(url)
        current_time = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
        
        if response.status_code == 200:
            print(f"[{current_time}] 重置后请求: 成功 - 限速已重置!")
        else:
            print(f"[{current_time}] 重置后请求: 失败 ({response.status_code}) - 限速未重置")

if __name__ == "__main__":
    run_test() 