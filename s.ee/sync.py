import requests
import os
from datetime import datetime

TOKEN = os.getenv('SM_MS_TOKEN')
url = "https://s.ee/api/v1/files"
headers = {"Authorization": TOKEN}

LOG_FILE = "download_log.txt"


def count_images():
    """统计 images 目录下的文件数量"""
    if not os.path.exists("images"):
        return 0
    return len([f for f in os.listdir("images") if os.path.isfile(os.path.join("images", f))])


def write_log(start_count, end_count):
    """把最新记录写到日志文件第一行"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_line = f"{now} - 任务开始前文件数量为：{start_count} 任务完成后文件数量为：{end_count}\n"

    old_content = ""
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            old_content = f.read()

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(new_line + old_content)


def fetch_all_files():
    page = 1
    all_data = []
    while True:
        params = {"page": page}
        response = requests.get(url, headers=headers, params=params)

        if response.status_code != 200:
            print(f"请求失败，状态码: {response.status_code}, 错误信息: {response.text}")
            break

        data = response.json()
        items = data.get('data', [])

        if not items:
            print(f"第 {page} 页无数据，翻页结束")
            break

        all_data.extend(items)
        print(f"第 {page} 页获取到 {len(items)} 条记录，累计 {len(all_data)} 条")
        page += 1

    return all_data


def download_file(url, filename):
    filepath = os.path.join("images", filename)

    response = requests.get(url, stream=True)
    if response.status_code == 200:
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        return True
    else:
        return False


if __name__ == "__main__":
    # 任务开始前统计
    start_count = count_images()
    print(f"任务开始前文件数量: {start_count}")

    all_data = fetch_all_files()
    print(f"总计获取到 {len(all_data)} 条记录")

    if not os.path.exists("images"):
        os.makedirs("images")

    c = 0
    for item in all_data:
        original = item['filename']
        store = item['storename']
        filename = f"{original}_{store}"
        file_url = item['url']
        c += 1

        ok = download_file(file_url, filename)
        status = "成功" if ok else "失败"
        print(f"\n[{c}/{len(all_data)}] {status} | {filename}")
        print(f"  URL: {file_url}")
        print("-" * 60)

    # 任务完成后统计并写日志
    end_count = count_images()
    write_log(start_count, end_count)
    print(f"\n任务完成后文件数量: {end_count}")
    print(f"日志已写入 {LOG_FILE}")