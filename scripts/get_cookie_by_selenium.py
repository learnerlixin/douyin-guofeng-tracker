from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time
import os

def get_cookie_by_selenium():
    # 使用脚本所在目录的绝对路径，确保chrome_profile位置固定
    script_dir = os.path.dirname(os.path.abspath(__file__))
    chrome_profile_path = os.path.join(script_dir, 'chrome_profile')
    
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument(f'--user-data-dir={chrome_profile_path}')
    
    driver = webdriver.Chrome(options=options)
    
    try:
        driver.get('https://www.douyin.com')
        time.sleep(3)
        
        print("请在浏览器中扫码登录...")
        
        # 等待登录完成
        timeout = 60
        start = time.time()
        while time.time() - start < timeout:
            cookies = driver.get_cookies()
            if any(c['name'] == 'sessionid' for c in cookies):
                print("✅ 检测到登录成功！")
                break
            time.sleep(2)
        else:
            print("❌ 登录超时")
            return None
        
        # 获取并保存Cookie
        cookies = driver.get_cookies()
        cookie_str = '; '.join([f"{c['name']}={c['value']}" for c in cookies])
        
        with open('cookies.txt', 'w', encoding='utf-8') as f:
            f.write(cookie_str)
        
        print(f"\n✅ 获取到 {len(cookies)} 个 Cookie")
        print(f"📄 已保存到: cookies.txt")
        print(f"📏 长度: {len(cookie_str)} 字符")
        
        return cookie_str
        
    finally:
        driver.quit()

if __name__ == "__main__":
    get_cookie_by_selenium()
