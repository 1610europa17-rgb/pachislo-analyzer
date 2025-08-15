#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日付ページ構造デバッグスクリプト
"""

import requests
from bs4 import BeautifulSoup

def debug_date_page():
    url = 'https://min-repo.com/2546071/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ja,en-US;q=0.7,en;q=0.3'
    }
    
    response = requests.get(url, headers=headers)
    print(f'Status: {response.status_code}')
    
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # ページタイトルを確認
    title = soup.find('title')
    print(f'Page title: {title.text if title else "No title"}')
    
    # 機種名のリンクを探す
    target_machine = "Lパチスロ革命機ヴァルヴレイヴ"
    print(f'\nLooking for machine: {target_machine}')
    
    links = soup.find_all('a')
    machine_links = []
    
    for link in links:
        text = link.text.strip()
        if target_machine in text:
            machine_links.append((text, link.get('href')))
    
    print(f'Machine links found: {len(machine_links)}')
    for i, (text, href) in enumerate(machine_links):
        print(f'{i+1}. {text} -> {href}')
    
    # テーブルを確認
    tables = soup.find_all('table')
    print(f'\nTables found: {len(tables)}')
    
    for i, table in enumerate(tables):
        rows = table.find_all('tr')
        print(f'Table {i+1}: {len(rows)} rows')
        
        if rows:
            first_row = rows[0]
            cells = first_row.find_all(['td', 'th'])
            print(f'  First row cells: {len(cells)}')
            if cells:
                print(f'  First cell text: "{cells[0].text.strip()}"')
        
        if len(rows) > 1:
            second_row = rows[1]
            cells = second_row.find_all(['td', 'th'])
            print(f'  Second row cells: {len(cells)}')
            if cells:
                print(f'  Second row first cell: "{cells[0].text.strip()}"')

if __name__ == "__main__":
    debug_date_page()
