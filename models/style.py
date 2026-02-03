"""スタイル設定を管理するデータクラス"""
from dataclasses import dataclass, asdict, field
from typing import Literal, List
import json


LineStyleType = Literal["solid", "dashed", "dotted", "dashdot"]
MarkerType = Literal["o", "s", "^", "v", "D", "x", "+", "*"]


# Matplotlib の linestyle 記法に変換するマッピング
LINE_STYLE_MAP = {
    "solid": "-",
    "dashed": "--",
    "dotted": ":",
    "dashdot": "-."
}

# マーカーの表示名とmatplotlibコードのマッピング
MARKER_DISPLAY_MAP = {
    "○ 丸": "o",
    "□ 四角": "s",
    "△ 三角(上)": "^",
    "▽ 三角(下)": "v",
    "◇ ひし形": "D",
    "× バツ": "x",
    "+ プラス": "+",
    "★ 星": "*"
}

MARKER_CODE_TO_DISPLAY = {v: k for k, v in MARKER_DISPLAY_MAP.items()}


@dataclass
class LineStyle:
    """個別の線のスタイル設定"""
    name: str = "Line 1"

    # 線の基本スタイル
    color: str = "#1f77b4"
    width: float = 2.0
    style: LineStyleType = "solid"

    # マーカー設定
    marker_visible: bool = False
    marker_type: MarkerType = "o"
    marker_size: float = 6.0

    # サンプルデータ用の関数タイプ
    data_func: str = "sin"  # "sin", "cos", "sin2x", "cos2x" など

    def get_linestyle(self) -> str:
        """matplotlib用のlinestyle文字列を取得"""
        return LINE_STYLE_MAP.get(self.style, "-")

    def to_plot_kwargs(self) -> dict:
        """plot() に渡すキーワード引数形式"""
        kwargs = {
            "color": self.color,
            "linewidth": self.width,
            "linestyle": self.get_linestyle(),
            "label": self.name,
        }
        if self.marker_visible:
            kwargs["marker"] = self.marker_type
            kwargs["markersize"] = self.marker_size
        return kwargs

    def to_dict(self) -> dict:
        """辞書形式でエクスポート"""
        return {
            "name": self.name,
            "color": self.color,
            "width": self.width,
            "style": self.style,
            "marker_visible": self.marker_visible,
            "marker_type": self.marker_type,
            "marker_size": self.marker_size,
            "data_func": self.data_func,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "LineStyle":
        """辞書からインスタンスを生成"""
        valid_keys = {
            "name", "color", "width", "style",
            "marker_visible", "marker_type", "marker_size", "data_func"
        }
        filtered = {k: v for k, v in d.items() if k in valid_keys}
        return cls(**filtered)


# デフォルトカラーパレット（matplotlib のデフォルト色）
DEFAULT_COLORS = [
    "#1f77b4",  # 青
    "#ff7f0e",  # オレンジ
    "#2ca02c",  # 緑
    "#d62728",  # 赤
    "#9467bd",  # 紫
    "#8c564b",  # 茶
    "#e377c2",  # ピンク
    "#7f7f7f",  # グレー
]

# デフォルトのデータ関数
DEFAULT_DATA_FUNCS = ["sin", "cos", "sin2x", "cos2x"]


@dataclass
class PlotStyle:
    """グラフ全体のスタイル設定"""

    # 複数の線スタイル
    lines: List[LineStyle] = field(default_factory=lambda: [LineStyle()])

    # グリッド
    grid_visible: bool = False
    grid_alpha: float = 0.3

    # 軸設定
    title: str = "スタイルプレビュー"
    xlabel: str = "X軸"
    ylabel: str = "Y軸"
    title_fontsize: int = 14
    label_fontsize: int = 12
    tick_fontsize: int = 10

    def add_line(self) -> LineStyle:
        """新しい線を追加"""
        index = len(self.lines)
        color = DEFAULT_COLORS[index % len(DEFAULT_COLORS)]
        data_func = DEFAULT_DATA_FUNCS[index % len(DEFAULT_DATA_FUNCS)]
        new_line = LineStyle(
            name=f"Line {index + 1}",
            color=color,
            data_func=data_func
        )
        self.lines.append(new_line)
        return new_line

    def remove_line(self, index: int) -> bool:
        """線を削除（最低1本は残す）"""
        if len(self.lines) > 1 and 0 <= index < len(self.lines):
            self.lines.pop(index)
            return True
        return False

    def to_dict(self) -> dict:
        """辞書形式でエクスポート"""
        return {
            "lines": [line.to_dict() for line in self.lines],
            "grid_visible": self.grid_visible,
            "grid_alpha": self.grid_alpha,
            "title": self.title,
            "xlabel": self.xlabel,
            "ylabel": self.ylabel,
            "title_fontsize": self.title_fontsize,
            "label_fontsize": self.label_fontsize,
            "tick_fontsize": self.tick_fontsize,
        }

    def to_json(self, indent: int = 2) -> str:
        """JSON形式でエクスポート"""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    def to_rcparams(self) -> dict:
        """matplotlib rcParams 形式に変換（最初の線のスタイルを基準）"""
        first_line = self.lines[0] if self.lines else LineStyle()
        return {
            "lines.color": first_line.color,
            "lines.linewidth": first_line.width,
            "lines.linestyle": first_line.get_linestyle(),
            "axes.grid": self.grid_visible,
            "grid.alpha": self.grid_alpha,
            "axes.titlesize": self.title_fontsize,
            "axes.labelsize": self.label_fontsize,
            "xtick.labelsize": self.tick_fontsize,
            "ytick.labelsize": self.tick_fontsize,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "PlotStyle":
        """辞書からインスタンスを生成"""
        lines_data = d.get("lines", [])
        lines = [LineStyle.from_dict(ld) for ld in lines_data] if lines_data else [LineStyle()]

        return cls(
            lines=lines,
            grid_visible=d.get("grid_visible", True),
            grid_alpha=d.get("grid_alpha", 0.3),
            title=d.get("title", "スタイルプレビュー"),
            xlabel=d.get("xlabel", "X軸"),
            ylabel=d.get("ylabel", "Y軸"),
            title_fontsize=d.get("title_fontsize", 14),
            label_fontsize=d.get("label_fontsize", 12),
            tick_fontsize=d.get("tick_fontsize", 10),
        )
