# scraper.py
import time, os, logging

# selenium: 模擬使用者操作瀏覽器的行為
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

from selenium.webdriver.support.ui import WebDriverWait # 取代time.sleep()
from selenium.webdriver.support import expected_conditions as EC    # 等待某個元素出現
from selenium.webdriver.common.by import By     # 選擇元素的方式


HOME_URL = "https://www.premierleague.com/en/matches"
# 第一比賽日網址
# https://www.premierleague.com/en/matches?competition=8&season=2025&matchweek=1

def get_matchweek_url(matchweek):
    return f"{HOME_URL}?competition=8&season=2025&matchweek={matchweek}"



def build_driver(chromedriver_path='chromedriver.exe', headless=True):    # headless: 不開啟瀏覽器視窗
    service = Service(executable_path=chromedriver_path) 
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument('--headless')  # 不會開啟視窗
    options.add_argument('--disable-gpu')  # 關閉GPU加速
    options.add_argument('--no-sandbox')   # 以最高權限執行
    options.add_argument('--disable-dev-shm-usage')  # 解決資源不足
    options.add_argument('--window-size=1920,1080')  # 設定視窗大小，避免某些元素無法被找到

    driver = webdriver.Chrome(service=service, options=options)
    return driver


def fetch(driver, url, wait_css="a.match-card", timeout=15, retries=2, sleep_between=2):
    """
    使用 selenium 取得網頁內容，並等待特定元素出現
    """
    last_exception = None

    for attempt in range(1, retries + 2):
        try:
            logging.info(f"Fetching URL: {url} (Attempt {attempt})")
            driver.get(url)

            wait = WebDriverWait(driver, timeout)
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, wait_css)))
            time.sleep(0.5)
            html = driver.page_source
            return html
        except Exception as e:
            logging.warning(f"Fetch attempt {attempt} failed: {e}")
            last_exception = e
            time.sleep(sleep_between)

    raise RuntimeError(f"Failed to fetch {url}") from last_exception



def save_matchweek_html(start=1, end=38, chromedriver_path='chromedriver.exe', headless=True):   # 可指定更新範圍

    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    if not os.path.exists("raw"):
        os.mkdir("raw")
    
    try:
        driver = build_driver(chromedriver_path, headless)

        for matchweek in range(start, end + 1):
            try: 
                # 從網址取得內容
                driver.get(get_matchweek_url(matchweek))
                html = fetch(driver, get_matchweek_url(matchweek))

                with open(f"raw/matchweek_{matchweek}.html", "w", encoding="utf-8") as f:
                    f.write(html)
                logging.info(f"Matchweek {matchweek} HTML saved.")

            except Exception as e:
                logging.error(f"Error saving matchweek {matchweek} HTML: {e}")
    
    finally:
        driver.quit()
        logging.info(f"\nDone saving matchweek {start} to {end}.\n")

if __name__ == "__main__":
    save_matchweek_html(4, 8)