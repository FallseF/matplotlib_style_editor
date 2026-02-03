# Matplotlib Style Editor

MatplotlibグラフのスタイルをリアルタイムでGUI調整できるツール。

## 機能

- **複数線プロット対応**: 線の追加・削除、個別スタイル設定
- **線スタイル**: 色、太さ、実線/破線/点線
- **マーカー**: ON/OFF、種類（○□△▽◇×+★）、サイズ
- **軸設定**: タイトル、X/Y軸ラベル、フォントサイズ
- **グリッド**: 表示/非表示、透明度
- **エクスポート**: JSON保存、Pythonコードコピー
- **日本語対応**: macOS/Windows/Linuxで日本語表示

## セットアップ

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install PySide6 matplotlib numpy pandas
```

## 起動

```bash
python main.py
```

## スクリーンショット

（後で追加）

## 技術スタック

- Python 3.10+
- PySide6 (Qt6)
- Matplotlib
- NumPy
- Pandas
