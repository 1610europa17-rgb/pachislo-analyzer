#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
パチスロデータ分析Webアプリケーション
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import tempfile
from datetime import datetime
from pachislo_analyzer import PachisloAnalyzer
import logging

app = Flask(__name__)

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def index():
    """メインページ"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    """分析実行API"""
    try:
        data = request.get_json()
        shop_tag = data.get('shop_tag')
        days = int(data.get('days', 5))
        
        if not shop_tag:
            return jsonify({'error': '店舗タグが指定されていません'}), 400
        
        # 分析実行
        analyzer = PachisloAnalyzer()
        results = analyzer.analyze_negative_machines(shop_tag, days)
        
        # 結果を整形
        formatted_results = {}
        for machine, negative_machines in results.items():
            formatted_results[machine] = {
                'count': len(negative_machines),
                'machines': sorted(negative_machines, key=lambda x: int(x) if x.isdigit() else 999)
            }
        
        return jsonify({
            'success': True,
            'shop_tag': shop_tag,
            'days': days,
            'results': formatted_results,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        
    except Exception as e:
        logger.error(f"分析エラー: {e}")
        return jsonify({'error': f'分析中にエラーが発生しました: {str(e)}'}), 500

@app.route('/download', methods=['POST'])
def download():
    """結果をファイルとしてダウンロード"""
    try:
        data = request.get_json()
        shop_tag = data.get('shop_tag')
        days = int(data.get('days', 5))
        results = data.get('results')
        
        if not all([shop_tag, results]):
            return jsonify({'error': '必要なデータが不足しています'}), 400
        
        # 一時ファイルを作成
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(f"直近{days}日間で差枚数がずっとプラスになっていない台\n")
            f.write("=" * 50 + "\n\n")
            
            for machine, data in results.items():
                f.write(f"【{machine}】\n")
                if data['count'] > 0:
                    f.write(f"対象台数: {data['count']}台\n")
                    f.write(f"台番号: {', '.join(data['machines'])}\n")
                else:
                    f.write("対象台なし\n")
                f.write("\n")
            
            temp_file = f.name
        
        return send_file(
            temp_file,
            as_attachment=True,
            download_name=f"pachislo_analysis_{shop_tag}_{days}days_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mimetype='text/plain'
        )
        
    except Exception as e:
        logger.error(f"ダウンロードエラー: {e}")
        return jsonify({'error': f'ダウンロード中にエラーが発生しました: {str(e)}'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)
