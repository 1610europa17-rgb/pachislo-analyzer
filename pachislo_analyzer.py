#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
パチスロデータ分析プログラム
指定された機種について、直近X日間で差枚数がずっとプラスになっていない台の台番号を抽出
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime, timedelta
import re
import time
import argparse
from typing import List, Dict, Set, Tuple
import logging
from config import *

# ログ設定
logging.basicConfig(level=getattr(logging, LOG_LEVEL), format=LOG_FORMAT)
logger = logging.getLogger(__name__)

class PachisloAnalyzer:
    """パチスロデータ分析クラス"""
    
    def __init__(self):
        self.base_url = BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ja,en-US;q=0.7,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # 対象機種リスト
        self.target_machines = TARGET_MACHINES
        
    def get_shop_data_urls(self, shop_tag: str, days: int) -> List[str]:
        """指定された店舗の直近X日間のデータURLを取得"""
        try:
            shop_url = f"{self.base_url}/tag/{shop_tag}/"
            logger.info(f"店舗URLにアクセス中: {shop_url}")
            
            response = self.session.get(shop_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # データ一覧テーブルを取得（複数のテーブルがある場合、データテーブルを特定）
            data_tables = soup.find_all('table')
            data_table = None
            
            # データテーブルを特定（行数が多く、セルが5個のテーブルを探す）
            for table in data_tables:
                rows = table.find_all('tr')
                if len(rows) > 50:  # 十分な行数がある
                    if rows and len(rows[0].find_all('td')) == 0:  # ヘッダー行が空
                        if len(rows) > 1 and len(rows[1].find_all('td')) == 5:  # データ行が5セル
                            data_table = table
                            break
            
            if not data_table:
                logger.error("データテーブルが見つかりません")
                return []
            
            # 日付リンクを取得
            date_links = []
            rows = data_table.find_all('tr')[1:]  # ヘッダー行を除外
            
            for row in rows[:days]:  # 指定された日数分
                cells = row.find_all('td')
                if cells and len(cells) >= 1:
                    # 最初のセルから日付リンクを探す
                    date_link = cells[0].find('a')
                    if date_link and date_link.get('href'):
                        href = date_link['href']
                        if href.startswith('/'):
                            date_links.append(self.base_url + href)
                        else:
                            date_links.append(href)
            
            logger.info(f"取得した日付リンク数: {len(date_links)}")
            return date_links
            
        except Exception as e:
            logger.error(f"店舗データURL取得エラー: {e}")
            return []
    
    def get_machine_data(self, date_url: str, machine_name: str) -> List[Dict]:
        """指定された日付と機種のデータを取得"""
        try:
            logger.info(f"機種データ取得中: {machine_name} - {date_url}")
            
            response = self.session.get(date_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 機種名のリンクを探す
            machine_link = None
            for link in soup.find_all('a'):
                if link.text.strip() == machine_name:
                    machine_link = link
                    break
            
            if not machine_link or not machine_link.get('href'):
                logger.warning(f"機種 {machine_name} のリンクが見つかりません")
                return []
            
            # 機種詳細ページにアクセス
            machine_href = machine_link['href']
            if machine_href.startswith('?'):
                # 相対パラメータの場合は現在のURLに追加
                machine_url = date_url + machine_href
            elif machine_href.startswith('/'):
                machine_url = self.base_url + machine_href
            else:
                machine_url = machine_href
            
            response = self.session.get(machine_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 台番号別データテーブルを取得（複数のテーブルがある場合、台番号データテーブルを特定）
            data_tables = soup.find_all('table')
            data_table = None
            
            # 台番号データテーブルを特定（最初のセルが「台番」のテーブルを探す）
            for table in data_tables:
                rows = table.find_all('tr')
                if rows and len(rows) > 1:
                    first_cell = rows[0].find(['td', 'th'])
                    if first_cell:
                        first_cell_text = first_cell.text.strip()
                        # 最初のセルが「台番」の場合
                        if first_cell_text == '台番':
                            data_table = table
                            break
            
            if not data_table:
                logger.warning(f"機種 {machine_name} のデータテーブルが見つかりません")
                return []
            
            # データを解析
            machine_data = []
            rows = data_table.find_all('tr')[1:]  # ヘッダー行を除外
            
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 3:  # 台番号、差枚、G数があることを確認
                    try:
                        # 最初のセルが台番号かチェック
                        first_cell_text = cells[0].text.strip()
                        if first_cell_text.isdigit():  # 台番号が数字の場合のみ処理
                            # 差枚とG数の値を安全に取得
                            diff_text = cells[1].text.strip()
                            g_text = cells[2].text.strip()
                            
                            # 「-」記号の場合は0として扱う
                            try:
                                diff_value = int(diff_text.replace(',', '')) if diff_text != '-' else 0
                                g_value = int(g_text.replace(',', '')) if g_text != '-' else 0
                                
                                machine_data.append({
                                    '台番号': first_cell_text,
                                    '差枚': diff_value,
                                    'G数': g_value,
                                    'BB数': 0,  # このサイトではBB数は別の形式で表示される可能性
                                    'RB数': 0   # このサイトではRB数は別の形式で表示される可能性
                                })
                            except ValueError:
                                # 数値変換に失敗した場合はスキップ
                                continue
                    except (ValueError, IndexError) as e:
                        logger.warning(f"データ解析エラー: {e}")
                        continue
            
            logger.info(f"機種 {machine_name} のデータ取得完了: {len(machine_data)}台")
            return machine_data
            
        except Exception as e:
            logger.error(f"機種データ取得エラー {machine_name}: {e}")
            return []
    
    def analyze_negative_machines(self, shop_tag: str, days: int) -> Dict[str, List[str]]:
        """指定された機種について、直近X日間で差枚数がずっとプラスになっていない台の台番号を抽出"""
        
        # 店舗の日付URLを取得
        date_urls = self.get_shop_data_urls(shop_tag, days)
        if not date_urls:
            logger.error("日付URLの取得に失敗しました")
            return {}
        
        # 各機種のデータを収集
        machine_history = {machine: {} for machine in self.target_machines}
        
        for i, date_url in enumerate(date_urls):
            logger.info(f"日付 {i+1}/{len(date_urls)} のデータを処理中...")
            
            for machine in self.target_machines:
                machine_data = self.get_machine_data(date_url, machine)
                
                # 台番号ごとの差枚数とG数を記録
                for data in machine_data:
                    machine_num = data['台番号']
                    if machine_num not in machine_history[machine]:
                        machine_history[machine][machine_num] = {'差枚': [], 'G数': []}
                    
                    machine_history[machine][machine_num]['差枚'].append(data['差枚'])
                    machine_history[machine][machine_num]['G数'].append(data['G数'])
                
                # サーバーに負荷をかけないよう少し待機
                time.sleep(REQUEST_DELAY)
        
        # 分析結果
        negative_machines = {}
        
        for machine in self.target_machines:
            negative_machines[machine] = []
            
            for machine_num, history in machine_history[machine].items():
                # G数が0より大きい日（データがある日）のみで差枚数をチェック
                valid_diffs = []
                for i, g_count in enumerate(history['G数']):
                    if g_count > 0:  # G数が0より大きい場合のみ
                        valid_diffs.append(history['差枚'][i])
                
                # データがある日で全て差枚数が0以下（プラスでない）かチェック
                if valid_diffs and all(diff <= 0 for diff in valid_diffs):
                    negative_machines[machine].append(machine_num)
            
            logger.info(f"機種 {machine}: プラスでない台数 {len(negative_machines[machine])}")
        
        return negative_machines
    
    def print_results(self, results: Dict[str, List[str]], days: int):
        """結果を表示"""
        print(f"\n=== 直近{days}日間で差枚数がずっとプラスになっていない台 ===")
        print()
        
        for machine, negative_machines in results.items():
            print(f"【{machine}】")
            if negative_machines:
                print(f"  対象台数: {len(negative_machines)}台")
                print(f"  台番号: {', '.join(sorted(negative_machines, key=lambda x: int(x) if x.isdigit() else 999))}")
            else:
                print("  対象台なし")
            print()

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='パチスロデータ分析プログラム')
    parser.add_argument('shop_tag', help='店舗のタグ（URLの一部）')
    parser.add_argument('days', type=int, help='分析する日数')
    parser.add_argument('--output', '-o', help='結果を保存するファイル名')
    
    args = parser.parse_args()
    
    analyzer = PachisloAnalyzer()
    
    print(f"店舗タグ: {args.shop_tag}")
    print(f"分析日数: {args.days}日")
    print("分析を開始します...")
    
    # 分析実行
    results = analyzer.analyze_negative_machines(args.shop_tag, args.days)
    
    # 結果表示
    analyzer.print_results(results, args.days)
    
    # ファイルに保存（指定された場合）
    if args.output:
        with open(args.output, 'w', encoding=DEFAULT_OUTPUT_ENCODING) as f:
            f.write(f"直近{args.days}日間で差枚数がずっとプラスになっていない台\n")
            f.write("=" * 50 + "\n\n")
            
            for machine, negative_machines in results.items():
                f.write(f"【{machine}】\n")
                if negative_machines:
                    f.write(f"対象台数: {len(negative_machines)}台\n")
                    f.write(f"台番号: {', '.join(sorted(negative_machines, key=lambda x: int(x) if x.isdigit() else 999))}\n")
                else:
                    f.write("対象台なし\n")
                f.write("\n")
        
        print(f"結果を {args.output} に保存しました")

if __name__ == "__main__":
    main()
   
