#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
パチスロデータ分析プログラムの設定ファイル
"""

# 対象機種リスト
TARGET_MACHINES = [
    "Lパチスロ革命機ヴァルヴレイヴ",
    "Lパチスロ かぐや様は告らせたい", 
    "Lパチスロからくりサーカス",
    "スマスロ モンスターハンターライズ"
]

# 基本設定
BASE_URL = "https://min-repo.com"
REQUEST_DELAY = 1  # リクエスト間の待機時間（秒）
MAX_RETRIES = 3    # 最大リトライ回数

# User-Agent設定
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

# ログ設定
LOG_LEVEL = "INFO"
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'

# 出力設定
DEFAULT_OUTPUT_ENCODING = 'utf-8'
