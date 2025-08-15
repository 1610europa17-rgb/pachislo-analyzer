#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
実際に取得されている日付を確認するデバッグスクリプト
"""

import requests
from bs4 import BeautifulSoup

def debug_actual_dates():
    url = 'https://min-repo.com/tag/%e3%83%94%e3%83%bc%e3%82%a2%e3%83%bc%e3%82%af%e5%8c%97%e5%8d%83%e4%bd%8fsss/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ja,en-US;q=0.7,en;q=0.3'
    }
    
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # データテーブルを特定
    data_tables = soup.find_all('table')
    data_table = None
    
    for table in data_tables:
        rows = table.find_all('tr')
        if len(rows) > 50:  # 十分な行数がある
            if rows and len(rows[0].find_all('td')) == 0:  # ヘッダー行が空
                if len(rows) > 1 and len(rows[1].find_all('td')) == 5:  # データ行が5セル
                    data_table = table
                    break
    
    if not data_table:
        print("データテーブルが見つかりません")
        return
    
    # 日付リンクを取得
    rows = data_table.find_all('tr')[1:]  # ヘッダー行を除外
    days = 4  # 4日間
    
    print(f"取得する日数: {days}日")
    print("実際に取得される日付:")
    
    date_links = []
    for i, row in enumerate(rows[:days]):
        cells = row.find_all('td')
        if cells and len(cells) >= 1:
            date_link = cells[0].find('a')
            if date_link and date_link.get('href'):
                date_text = date_link.text.strip()
                href = date_link['href']
                if href.startswith('/'):
                    full_url = 'https://min-repo.com' + href
                else:
                    full_url = href
                date_links.append(full_url)
                print(f"{i+1}: {date_text} -> {full_url}")
    
    print(f"\n取得された日付リンク数: {len(date_links)}")
    
    # 最初の日付ページのタイトルを確認
    if date_links:
        print(f"\n最初の日付ページの確認:")
        response = requests.get(date_links[0], headers=headers)
        soup = BeautifulSoup(response.content, 'html.parser')
        title = soup.find('title')
        print(f"ページタイトル: {title.text if title else 'No title'}")

if __name__ == "__main__":
    debug_actual_dates()
