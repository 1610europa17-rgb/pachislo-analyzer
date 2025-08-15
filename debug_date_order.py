#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日付順序デバッグスクリプト
"""

import requests
from bs4 import BeautifulSoup

def debug_date_order():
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
    
    # 日付リンクを取得して順序を確認
    rows = data_table.find_all('tr')[1:]  # ヘッダー行を除外
    
    print("テーブルの行数:", len(rows))
    print("\n最初の10行の日付:")
    
    for i, row in enumerate(rows[:10]):
        cells = row.find_all('td')
        if cells and len(cells) >= 1:
            date_link = cells[0].find('a')
            if date_link:
                date_text = date_link.text.strip()
                href = date_link.get('href', '')
                print(f"{i+1}: {date_text} -> {href}")
    
    print("\n最後の10行の日付:")
    
    for i, row in enumerate(rows[-10:]):
        cells = row.find_all('td')
        if cells and len(cells) >= 1:
            date_link = cells[0].find('a')
            if date_link:
                date_text = date_link.text.strip()
                href = date_link.get('href', '')
                print(f"{len(rows)-9+i}: {date_text} -> {href}")

if __name__ == "__main__":
    debug_date_order()
