#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
パチスロデータ分析プログラムのテストスクリプト
"""

import sys
import os
from pachislo_analyzer import PachisloAnalyzer

def test_analyzer():
    """分析プログラムのテスト実行"""
    
    print("パチスロデータ分析プログラムのテストを開始します...")
    print()
    
    # テスト用の設定
    shop_tag = "%e3%83%94%e3%83%bc%e3%82%a2%e3%83%bc%e3%82%af%e5%8c%97%e5%8d%83%e4%bd%8fsss"  # ピーアーク北千住SSS
    test_days = 3  # テスト用に3日間
    
    try:
        analyzer = PachisloAnalyzer()
        
        print(f"店舗タグ: {shop_tag}")
        print(f"テスト日数: {test_days}日")
        print("対象機種:")
        for machine in analyzer.target_machines:
            print(f"  - {machine}")
        print()
        
        # 店舗データURLの取得テスト
        print("1. 店舗データURLの取得テスト...")
        date_urls = analyzer.get_shop_data_urls(shop_tag, test_days)
        if date_urls:
            print(f"   成功: {len(date_urls)}個のURLを取得")
            for i, url in enumerate(date_urls, 1):
                print(f"   {i}. {url}")
        else:
            print("   失敗: URLの取得に失敗しました")
            return False
        print()
        
        # 機種データの取得テスト（最初の機種のみ）
        print("2. 機種データの取得テスト...")
        if date_urls:
            first_machine = analyzer.target_machines[0]
            machine_data = analyzer.get_machine_data(date_urls[0], first_machine)
            if machine_data:
                print(f"   成功: {first_machine} のデータを {len(machine_data)}台分取得")
                print(f"   サンプルデータ:")
                for i, data in enumerate(machine_data[:3], 1):  # 最初の3台のみ表示
                    print(f"     台{i}: 台番号={data['台番号']}, 差枚={data['差枚']}, G数={data['G数']}")
            else:
                print(f"   失敗: {first_machine} のデータ取得に失敗しました")
        print()
        
        print("テスト完了！")
        return True
        
    except Exception as e:
        print(f"テスト中にエラーが発生しました: {e}")
        return False

def main():
    """メイン関数"""
    print("=" * 60)
    print("パチスロデータ分析プログラム - テストスクリプト")
    print("=" * 60)
    print()
    
    success = test_analyzer()
    
    print()
    print("=" * 60)
    if success:
        print("✅ テストが正常に完了しました")
        print("本格的な分析を実行するには以下のコマンドを使用してください:")
        print("python pachislo_analyzer.py <店舗タグ> <分析日数>")
    else:
        print("❌ テストが失敗しました")
        print("設定やネットワーク接続を確認してください")
    print("=" * 60)

if __name__ == "__main__":
    main()
