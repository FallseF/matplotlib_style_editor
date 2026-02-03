"""Matplotlibグラフを表示するキャンバスウィジェット"""
import numpy as np
import platform
import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import matplotlib

import sys
sys.path.insert(0, str(__file__).rsplit("/", 2)[0])
from models.style import PlotStyle, LineStyle


# 実データのパス（Research-Dataから）
SAMPLE_DATA_PATH = "/Users/yutoaoki/Documents/Research-Data/processed/ltw/ltw_mobility_results.csv"


def setup_japanese_font():
    """日本語フォントを設定"""
    system = platform.system()

    if system == "Darwin":  # macOS
        font_candidates = [
            "Hiragino Sans",
            "Hiragino Maru Gothic Pro",
            "AppleGothic",
        ]
    elif system == "Windows":
        font_candidates = [
            "Yu Gothic",
            "Meiryo",
            "MS Gothic",
        ]
    else:  # Linux
        font_candidates = [
            "Noto Sans CJK JP",
            "IPAGothic",
            "TakaoPGothic",
        ]

    # フォールバック
    font_candidates.append("sans-serif")

    # rcParamsで設定
    matplotlib.rcParams["font.family"] = font_candidates
    matplotlib.rcParams["axes.unicode_minus"] = False  # マイナス記号の文字化け防止


# モジュール読み込み時にフォント設定
setup_japanese_font()


def load_research_data():
    """Research-Dataから実データを読み込む"""
    try:
        df = pd.read_csv(SAMPLE_DATA_PATH)
        # PIとNMPIのデータを分離
        pi_data = df[df['device_type'] == 'PI']
        nmpi_data = df[df['device_type'] == 'NMPI']

        return {
            'PI': {
                'x': pi_data['L_um'].values,
                'y': pi_data['mu_sat_cm2Vs'].values,
            },
            'NMPI': {
                'x': nmpi_data['L_um'].values,
                'y': nmpi_data['mu_sat_cm2Vs'].values,
            }
        }
    except Exception as e:
        print(f"データ読み込みエラー: {e}")
        return None


# モジュール読み込み時にデータをロード
RESEARCH_DATA = load_research_data()


def generate_sample_data(func_type: str, x: np.ndarray) -> np.ndarray:
    """データ関数タイプに基づいてサンプルデータを生成"""
    if func_type == "sin":
        return np.sin(x)
    elif func_type == "cos":
        return np.cos(x)
    elif func_type == "sin2x":
        return np.sin(2 * x)
    elif func_type == "cos2x":
        return np.cos(2 * x)
    else:
        return np.sin(x)  # デフォルト


class PlotCanvas(FigureCanvasQTAgg):
    """Matplotlibグラフをリアルタイムで表示・更新するキャンバス"""

    def __init__(self, parent=None, use_research_data=True):
        # Figure作成
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.fig.patch.set_facecolor("#ffffff")
        super().__init__(self.fig)
        self.setParent(parent)

        # Axes作成
        self.ax = self.fig.add_subplot(111)

        # 実データを使うかどうか
        self.use_research_data = use_research_data and RESEARCH_DATA is not None

        if self.use_research_data:
            # 実データを使用
            self.data_sets = [
                {'x': RESEARCH_DATA['PI']['x'], 'y': RESEARCH_DATA['PI']['y'], 'name': 'PI'},
                {'x': RESEARCH_DATA['NMPI']['x'], 'y': RESEARCH_DATA['NMPI']['y'], 'name': 'NMPI'},
            ]
        else:
            # サンプルデータのX座標
            self.x = np.linspace(0, 2 * np.pi, 100)
            self.data_sets = None

        # 線オブジェクトを保持（効率的な更新用）
        self._lines = []

        # 現在のスタイル
        self._current_style = PlotStyle()

        # 実データモードの場合はスタイルを調整
        if self.use_research_data:
            self._setup_research_style()

        # 初期描画
        self._initial_draw()

    def _setup_research_style(self):
        """実データ用にスタイルを初期化"""
        # 2つのデータセット用にスタイルを設定
        self._current_style.lines = [
            LineStyle(name='PI', color='#1f77b4', marker_visible=True, marker_type='o', marker_size=8.0),
            LineStyle(name='NMPI', color='#ff7f0e', marker_visible=True, marker_type='s', marker_size=8.0),
        ]
        # 軸ラベルを実データ用に設定
        self._current_style.title = 'Channel Length vs Saturation Mobility'
        self._current_style.xlabel = 'Channel Length L (μm)'
        self._current_style.ylabel = 'Saturation Mobility μsat (cm²/Vs)'

    def _initial_draw(self):
        """初期描画"""
        self._redraw_all(self._current_style)
        self.fig.tight_layout()

    def _redraw_all(self, style: PlotStyle):
        """全ての線を再描画"""
        # 既存の線をクリア
        self.ax.clear()
        self._lines = []

        if self.use_research_data and self.data_sets:
            # 実データを使用（散布図として描画）
            for i, (data, line_style) in enumerate(zip(self.data_sets, style.lines)):
                kwargs = {
                    'color': line_style.color,
                    'label': line_style.name,
                    'linestyle': 'none',  # 線なし（散布図）
                }
                if line_style.marker_visible:
                    kwargs['marker'] = line_style.marker_type
                    kwargs['markersize'] = line_style.marker_size
                else:
                    kwargs['marker'] = 'o'
                    kwargs['markersize'] = 6

                line, = self.ax.plot(data['x'], data['y'], **kwargs)
                self._lines.append(line)
        else:
            # サンプルデータを使用
            for line_style in style.lines:
                y = generate_sample_data(line_style.data_func, self.x)
                kwargs = line_style.to_plot_kwargs()
                line, = self.ax.plot(self.x, y, **kwargs)
                self._lines.append(line)

        # 軸設定
        self.ax.set_title(style.title, fontsize=style.title_fontsize)
        self.ax.set_xlabel(style.xlabel, fontsize=style.label_fontsize)
        self.ax.set_ylabel(style.ylabel, fontsize=style.label_fontsize)
        self.ax.tick_params(axis='both', labelsize=style.tick_fontsize, direction='in')

        # グリッド
        if style.grid_visible:
            self.ax.grid(True, alpha=style.grid_alpha)
        else:
            self.ax.grid(False)

        # 凡例（複数線の場合のみ表示）
        if len(style.lines) > 1:
            self.ax.legend(loc='best')

        self.fig.tight_layout()

    def update_style(self, style: PlotStyle):
        """スタイルを適用してグラフを更新（常に完全再描画）"""
        self._current_style = style
        self._redraw_all(style)
        self.draw_idle()

    def force_redraw(self, style: PlotStyle):
        """強制的に全て再描画"""
        self._current_style = style
        self._redraw_all(style)
        self.draw_idle()
