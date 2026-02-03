"""スタイルのエクスポートユーティリティ"""
import json
from pathlib import Path

import sys
sys.path.insert(0, str(__file__).rsplit("/", 2)[0])
from models.style import PlotStyle


def export_to_json(style: PlotStyle, filepath: str | Path) -> None:
    """スタイルをJSONファイルに保存"""
    filepath = Path(filepath)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(style.to_json())


def export_to_rcparams(style: PlotStyle) -> str:
    """rcParams形式のPythonコードを生成"""
    rcparams = style.to_rcparams()
    lines = ["import matplotlib.pyplot as plt", "", "plt.rcParams.update({"]
    for key, value in rcparams.items():
        if isinstance(value, str):
            lines.append(f'    "{key}": "{value}",')
        else:
            lines.append(f'    "{key}": {value},')
    lines.append("})")
    return "\n".join(lines)


def load_from_json(filepath: str | Path) -> PlotStyle:
    """JSONファイルからスタイルを読み込み"""
    filepath = Path(filepath)
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    return PlotStyle.from_dict(data)
