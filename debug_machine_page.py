#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
機種詳細ページ構造デバッグスクリプト
"""

import requests
from bs4 import BeautifulSoup

def debug_machine_page():
    # 機種詳細ページのURL
    date_url = 'https://min-repo.com/2546071/'
    machine_param = '?kishu=L%E3%83%91%E3%83%81%E3%82%B9%E3%83%AD%E9%9D%A9%E5%91%BD%E6%A9%9F%E3%83%B4%E3%82%A1%E3%83%AB%E3%83%B4%E3%83%AC%E3%82%A4%E3%83%B4'
    machine_url = date_url + machine_param
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ja,en-US;q=0.7,en;q=0.3'
    }
    
    response = requests.get(machine_url, headers=headers)
    print(f'Status: {response.status_code}')
    print(f'URL: {machine_url}')
    
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # ページタイトルを確認
    title = soup.find('title')
    print(f'Page title: {title.text if title else "No title"}')
    
    # テーブルを確認
    tables = soup.find_all('table')
    print(f'\nTables found: {len(tables)}')
    
    for i, table in enumerate(tables):
        rows = table.find_all('tr')
        print(f'\nTable {i+1}: {len(rows)} rows')
        
        if rows:
            # 最初の行を確認
            first_row = rows[0]
            cells = first_row.find_all(['td', 'th'])
            print(f'  First row cells: {len(cells)}')
            for j, cell in enumerate(cells[:3]):  # 最初の3セルのみ表示
                print(f'    Cell {j+1}: "{cell.text.strip()}"')
        
        if len(rows) > 1:
            # 2番目の行を確認
            second_row = rows[1]
            cells = second_row.find_all(['td', 'th'])
            print(f'  Second row cells: {len(cells)}')
            for j, cell in enumerate(cells[:3]):  # 最初の3セルのみ表示
                print(f'    Cell {j+1}: "{cell.text.strip()}"')
        
        if len(rows) > 2:
            # 3番目の行を確認
            third_row = rows[2]
            cells = third_row.find_all(['td', 'th'])
            print(f'  Third row cells: {len(cells)}')
            for j, cell in enumerate(cells[:3]):  # 最初の3セルのみ表示
                print(f'    Cell {j+1}: "{cell.text.strip()}"')

if __name__ == "__main__":
    debug_machine_page()
