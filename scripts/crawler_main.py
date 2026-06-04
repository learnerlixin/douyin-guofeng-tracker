import httpx
import asyncio
import re
import json
import time
import datetime
import os
from user_sec_uid import sec_uid_list

root_dir = os.path.dirname(os.path.abspath(__file__))
HOMEPAGE_HTML_DIR = f"{root_dir}/homepage_html"
RESULT_DIR = f"{root_dir}/crawl_results"
COOKIE_TXT = f"{root_dir}/cookies.txt"

def create_dir():
    if not os.path.exists(HOMEPAGE_HTML_DIR):
        os.makedirs(HOMEPAGE_HTML_DIR, exist_ok=True)
    if not os.path.exists(RESULT_DIR):
        os.makedirs(RESULT_DIR, exist_ok=True)

async def fetch_douyin_user_page(sec_uid: str, cookie: str) -> str:
    headers = {}
    headers["Cookie"] = cookie
    headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.4389.90 Safari/537.36"

    user_url = f"https://www.douyin.com/user/{sec_uid}?from_tab_name=main"
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        response = await client.get(user_url, headers=headers)
        response.raise_for_status()
        with open(os.path.join(HOMEPAGE_HTML_DIR, f"{sec_uid}.html"), "w", encoding="utf-8") as f:
            f.write(response.text)
        return response.text


def parse_user_page(sec_uid: str, html: str):
    all_matches = re.findall(rf'<script nonce=".+?" crossorigin="anonymous">self\.__pace_f\.push\(\[\d+?,"\d:\[\\"\$\\",\\"\$L9\\",null,(.*{sec_uid}.*)\]\\n"]\)</script>', html)
    for each_data in all_matches:
        try:
            data_json = json.loads((each_data.replace("\\", "").replace('"{', '{').replace('}"', '}')))
            assert data_json["user"]["user"]["secUid"] == sec_uid
            return data_json["user"]["user"]["nickname"], data_json["user"]["user"]["desc"]
        except:
            pass
    return None


async def main():

    create_dir()

    if not os.path.exists(COOKIE_TXT):
        print("Cookie file not found. Please run get_cookie_by_selenium.py to get the cookie.")
        return

    with open(COOKIE_TXT, "r", encoding="utf-8") as f:
        cookie = f.read().strip()

    home_page_introduction = {}
    success_count = 0
    
    for sec_uid, nickname in sec_uid_list.items():
        try:
            html = await fetch_douyin_user_page(sec_uid, cookie)
            result = parse_user_page(sec_uid, html)
            if result:
                home_page_introduction.update({sec_uid: result})
                success_count += 1
            else:
                print(f"{nickname}: Failed to fetch data")
        except Exception as e:
            print(f"{nickname}: Error - {str(e)}")
        time.sleep(0.5)
    
    if success_count == 0:
        print("\n❌ 所有用户数据都获取失败。")
        return
    
    for sec_uid, introduction in home_page_introduction.items():
        print(f"{introduction}")

    with open(os.path.join(RESULT_DIR, f"{datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json"), "w", encoding="utf-8") as f:
        json.dump(home_page_introduction, f, ensure_ascii=False, indent=4)


if __name__ == "__main__":
    asyncio.run(main())
