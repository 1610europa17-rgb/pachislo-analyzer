#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
サイト構造デバッグスクリプト
"""

import requests
from bs4 import BeautifulSoup

def debug_site():
    url = 'https://min-repo.com/tag/%e3%83%94%e3%83%bc%e3%82%a2%e3%83%bc%e3%82%af%e5%8c%97%e5%8d%83%e4%bd%8fsss/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ja,en-US;q=0.7,en;q=0.3'
    }
    
    response = requests.get(url, headers=headers)
    print(f'Status: {response.status_code}')
    
    soup = BeautifulSoup(response.content, 'html.parser')
    tables = soup.find_all('table')
    print(f'Tables found: {len(tables)}')
    
    for i, table in enumerate(tables):
        print(f'Table {i+1} classes: {table.get("class", "No class")}')
        rows = table.find_all('tr')
        print(f'Table {i+1} rows: {len(rows)}')
        
        if rows:
            print(f'First row cells: {len(rows[0].find_all("td"))}')
            if len(rows) > 1:
                print(f'Second row cells: {len(rows[1].find_all("td"))}')
        print('---')
    
    # リンクを探す
    links = soup.find_all('a')
    date_links = []
    for link in links:
        href = link.get('href', '')
        if '/tag/' in href and any(char.isdigit() for char in link.text):
            date_links.append((link.text.strip(), href))
    
    print(f'Date links found: {len(date_links)}')
    for i, (text, href) in enumerate(date_links[:5]):
        print(f'{i+1}. {text} -> {href}')

if __name__ == "__main__":
    debug_site()
