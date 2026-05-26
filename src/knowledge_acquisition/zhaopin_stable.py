# -*- coding: utf-8 -*-

import time
import random
import csv
import re
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options

import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

# ==================== 配置 ====================
KEYWORDS = ["Java", "Python", "C++", "C#", "HTML5", "JavaScript"]
MAX_PAGES = 50             # 每个关键词最多采集的页数
OUTPUT_FILE_TEMPLATE = "data_original/zhaopin_positions_{keyword}.csv"
FIELD_NAMES = [
    '岗位名称', '公司名称', '薪资', '工作地点', '经验要求', '学历要求',
    '公司性质', '公司规模', '公司行业', '职位福利', '技能标签', '详情页链接', '关键词'
]

# ==================== Edge驱动 ====================
def get_edge_driver():
    edge_options = Options()
    edge_options.add_argument('--disable-blink-features=AutomationControlled')
    edge_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    edge_options.add_experimental_option('useAutomationExtension', False)
    # edge_options.add_argument('--headless')
    driver = webdriver.Edge(options=edge_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

# ==================== 搜索 ====================
def search(driver, keyword):
    driver.get("https://www.zhaopin.com/sou/")
    time.sleep(2)

    try:
        keyword_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input.query-search__content-input"))
        )
        keyword_input.clear()
        keyword_input.send_keys(keyword)
        print(f"已输入关键词: {keyword}")
        time.sleep(0.5)
    except Exception as e:
        print(f"未找到关键词输入框: {e}")
        return False

    try:
        search_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.query-search__content-button"))
        )
        search_btn.click()
        print("已点击搜索按钮")
    except Exception as e:
        print(f"未找到搜索按钮: {e}")
        return False

    time.sleep(3)
    return True

# ==================== 获取当前页卡片 ====================
def get_current_page_cards(driver):
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.joblist-box__item"))
        )
        cards = driver.find_elements(By.CSS_SELECTOR, "div.joblist-box__item")
        return cards
    except:
        return []

# ==================== 解析卡片（丢弃无技能标签的职位） ====================
def parse_job_card(card, keyword):
    # ----- 岗位名称与链接 -----
    job_title = ""
    detail_url = ""
    title_selectors = ["a.jobinfo__name", "a.position-title", "a.job-title", "h3 a"]
    for sel in title_selectors:
        try:
            elem = card.find_element(By.CSS_SELECTOR, sel)
            job_title = elem.text.strip()
            detail_url = elem.get_attribute("href")
            if job_title:
                break
        except:
            continue
    if not job_title:
        return None

    # ----- 公司名称 -----
    company_name = ""
    company_selectors = ["a.companyinfo__name", ".company-name a", ".companyName"]
    for sel in company_selectors:
        try:
            company_name = card.find_element(By.CSS_SELECTOR, sel).text.strip()
            if company_name:
                break
        except:
            continue

    # ----- 薪资 -----
    salary = ""
    try:
        salary = card.find_element(By.CSS_SELECTOR, "p.jobinfo__salary").text.strip()
    except:
        pass

    # ----- 地点、经验、学历 -----
    location = exp = edu = ""
    try:
        info_items = card.find_elements(By.CSS_SELECTOR, "div.jobinfo__other-info-item")
        if len(info_items) >= 1:
            location = info_items[0].text.strip()
        if len(info_items) >= 2:
            exp = info_items[1].text.strip()
        if len(info_items) >= 3:
            edu = info_items[2].text.strip()
    except:
        pass

    # ----- 技能标签（必须非空）-----
    skills = []
    try:
        skill_elems = card.find_elements(By.CSS_SELECTOR, "div.jobinfo__tag div.joblist-box__item-tag")
        skills = [s.text.strip() for s in skill_elems if s.text.strip()]
    except:
        pass

    # 如果没有技能标签，直接丢弃该职位
    if not skills:
        return None

    # ----- 公司信息 -----
    company_type = company_scale = company_industry = ""
    try:
        company_tags = card.find_elements(By.CSS_SELECTOR, "div.companyinfo__tag div.joblist-box__item-tag")
        if len(company_tags) >= 1:
            company_type = company_tags[0].text.strip()
        if len(company_tags) >= 2:
            company_scale = company_tags[1].text.strip()
        if len(company_tags) >= 3:
            company_industry = company_tags[2].text.strip()
    except:
        pass

    return {
        '岗位名称': job_title,
        '公司名称': company_name,
        '薪资': salary,
        '工作地点': location,
        '经验要求': exp,
        '学历要求': edu,
        '公司性质': company_type,
        '公司规模': company_scale,
        '公司行业': company_industry,
        '职位福利': "",
        '技能标签': ', '.join(skills),
        '详情页链接': detail_url,
        '关键词': keyword
    }

# ==================== 翻页（混合策略） ====================
def go_to_next_page(driver):
    # 策略一：点击按钮
    try:
        next_btn = WebDriverWait(driver, 3).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "a.btn.soupager__btn:last-child"))
        )
        if 'disabled' in next_btn.get_attribute('class') or not next_btn.is_enabled():
            return False
        next_btn.click()
        print("✓ 翻页成功（点击按钮）")
        return True
    except:
        pass

    # 策略二：构造URL
    try:
        current_url = driver.current_url
        match = re.search(r'/p(\d+)', current_url)
        if not match:
            if '/p' not in current_url:
                if current_url.endswith('/'):
                    next_url = current_url + 'p2'
                else:
                    next_url = current_url + '/p2'
            else:
                next_url = current_url + 'p2'
        else:
            current_page = int(match.group(1))
            next_page = current_page + 1
            next_url = re.sub(r'/p\d+', f'/p{next_page}', current_url)
        driver.get(next_url)
        print(f"✓ 翻页成功（构造URL）")
        return True
    except Exception as e:
        print(f"翻页失败: {e}")
        return False

# ==================== 保存CSV ====================
def save_to_csv(data_list, filename):
    if not data_list:
        print("没有数据可保存")
        return
    output_dir = os.path.dirname(filename)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=FIELD_NAMES)
        writer.writeheader()
        writer.writerows(data_list)
    print(f"已保存 {len(data_list)} 条数据到 {filename}")

# ==================== 采集单个关键词 ====================
def collect_keyword(driver, keyword, max_pages):
    print(f"\n{'='*60}")
    print(f"开始采集关键词: {keyword}")
    print(f"{'='*60}")

    if not search(driver, keyword):
        print(f"关键词 {keyword} 搜索失败，跳过")
        return []

    all_jobs = []
    current_page = 1
    while current_page <= max_pages:
        print(f"\n--- [{keyword}] 正在采集第 {current_page} 页 ---")
        cards = get_current_page_cards(driver)
        if not cards:
            print(f"第 {current_page} 页未获取到卡片，停止翻页")
            break
        print(f"第 {current_page} 页共 {len(cards)} 个卡片")

        success = 0
        for card in cards:
            job_data = parse_job_card(card, keyword)
            if job_data:
                all_jobs.append(job_data)
                success += 1
        print(f"第 {current_page} 页解析完成: 成功（有技能标签）{success} 个，失败（无技能标签或无效）{len(cards)-success} 个")

        # 翻页前固定等待5秒
        if current_page >= max_pages:
            print(f"已达到设定最大页数 {max_pages}，停止翻页")
            break
        if not go_to_next_page(driver):
            print("无法翻到下一页，采集结束")
            break
        current_page += 1
        print("等待 5-8 秒后加载下一页...")
        time.sleep(random.uniform(5, 8))

    return all_jobs

# ==================== 主流程 ====================
def main():
    print("智联招聘爬虫启动 - 多关键词批量采集版")
    print(f"关键词列表: {KEYWORDS}")
    print(f"每个关键词最大页数: {MAX_PAGES}")
    print("注意：只保留技能标签非空的职位，每页间隔 5-8 秒")
    driver = get_edge_driver()
    try:
        for keyword in KEYWORDS:
            jobs = collect_keyword(driver, keyword, MAX_PAGES)
            if jobs:
                filename = OUTPUT_FILE_TEMPLATE.format(keyword=keyword)
                save_to_csv(jobs, filename)
            else:
                print(f"关键词 {keyword} 未采集到任何有效职位（要求有技能标签）")

            # 关键词之间延时15-25秒，避免封锁
            if keyword != KEYWORDS[-1]:
                print(f"\n等待 15-25 秒后切换下一个关键词...")
                time.sleep(random.uniform(15, 25))

        print("\n所有关键词采集完成！")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
