"""スタイル調整用のコントロールパネル"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QSlider, QDoubleSpinBox, QSpinBox, QComboBox, QCheckBox,
    QPushButton, QColorDialog, QGroupBox, QFileDialog,
    QMessageBox, QLineEdit, QScrollArea, QFrame
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QColor

import sys
sys.path.insert(0, str(__file__).rsplit("/", 2)[0])
from models.style import PlotStyle, LineStyle, MARKER_DISPLAY_MAP, MARKER_CODE_TO_DISPLAY


class ColorButton(QPushButton):
    """カラーピッカーを開くボタン"""
    color_changed = Signal(str)

    def __init__(self, initial_color: str = "#1f77b4", parent=None):
        super().__init__(parent)
        self._color = initial_color
        self._update_button_style()
        self.clicked.connect(self._open_color_dialog)
        self.setFixedHeight(30)

    @property
    def color(self) -> str:
        return self._color

    @color.setter
    def color(self, value: str):
        self._color = value
        self._update_button_style()

    def _update_button_style(self):
        """ボタンの背景色を更新"""
        qcolor = QColor(self._color)
        brightness = (qcolor.red() * 299 + qcolor.green() * 587 + qcolor.blue() * 114) / 1000
        text_color = "#000000" if brightness > 128 else "#ffffff"

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self._color};
                color: {text_color};
                border: 1px solid #888;
                border-radius: 4px;
                padding: 4px 8px;
            }}
            QPushButton:hover {{
                border: 2px solid #444;
            }}
        """)
        self.setText(self._color)

    def _open_color_dialog(self):
        """カラーピッカーダイアログを開く"""
        color = QColorDialog.getColor(
            QColor(self._color),
            self,
            "線の色を選択"
        )
        if color.isValid():
            self._color = color.name()
            self._update_button_style()
            self.color_changed.emit(self._color)


class ControlPanel(QWidget):
    """スタイル調整用コントロールパネル"""
    style_changed = Signal(PlotStyle)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._style = PlotStyle()
        self._current_line_index = 0
        self._updating_ui = False  # UI更新中フラグ（無限ループ防止）
        self._setup_ui()
        self._connect_signals()
        self._update_ui_from_style()

    def _setup_ui(self):
        """UIをセットアップ"""
        # スクロール可能にする
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(12)

        # === 線の選択 ===
        line_select_group = QGroupBox("線の選択")
        line_select_layout = QVBoxLayout(line_select_group)

        select_row = QHBoxLayout()
        self.line_combo = QComboBox()
        self.line_combo.setMinimumWidth(120)
        select_row.addWidget(self.line_combo, 1)

        self.add_line_button = QPushButton("+")
        self.add_line_button.setFixedWidth(30)
        self.add_line_button.setToolTip("線を追加")
        select_row.addWidget(self.add_line_button)

        self.remove_line_button = QPushButton("-")
        self.remove_line_button.setFixedWidth(30)
        self.remove_line_button.setToolTip("線を削除")
        select_row.addWidget(self.remove_line_button)

        line_select_layout.addLayout(select_row)
        layout.addWidget(line_select_group)

        # === 線のスタイル ===
        line_group = QGroupBox("線のスタイル")
        line_layout = QVBoxLayout(line_group)

        # 色
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("色:"))
        self.color_button = ColorButton()
        color_layout.addWidget(self.color_button, 1)
        line_layout.addLayout(color_layout)

        # 太さ
        width_layout = QHBoxLayout()
        width_layout.addWidget(QLabel("太さ:"))

        self.width_slider = QSlider(Qt.Horizontal)
        self.width_slider.setRange(5, 100)
        width_layout.addWidget(self.width_slider, 1)

        self.width_spinbox = QDoubleSpinBox()
        self.width_spinbox.setRange(0.5, 10.0)
        self.width_spinbox.setSingleStep(0.1)
        self.width_spinbox.setFixedWidth(70)
        width_layout.addWidget(self.width_spinbox)

        line_layout.addLayout(width_layout)

        # スタイル（実線/破線など）
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel("種類:"))
        self.style_combo = QComboBox()
        self.style_combo.addItems(["実線", "破線", "点線", "一点鎖線"])
        style_layout.addWidget(self.style_combo, 1)
        line_layout.addLayout(style_layout)

        layout.addWidget(line_group)

        # === マーカー ===
        marker_group = QGroupBox("マーカー")
        marker_layout = QVBoxLayout(marker_group)

        self.marker_checkbox = QCheckBox("マーカーを表示")
        marker_layout.addWidget(self.marker_checkbox)

        # マーカー種類
        marker_type_layout = QHBoxLayout()
        marker_type_layout.addWidget(QLabel("種類:"))
        self.marker_combo = QComboBox()
        self.marker_combo.addItems(list(MARKER_DISPLAY_MAP.keys()))
        marker_type_layout.addWidget(self.marker_combo, 1)
        marker_layout.addLayout(marker_type_layout)

        # マーカーサイズ
        marker_size_layout = QHBoxLayout()
        marker_size_layout.addWidget(QLabel("サイズ:"))

        self.marker_size_slider = QSlider(Qt.Horizontal)
        self.marker_size_slider.setRange(20, 200)  # 2.0 - 20.0 を 10倍で表現
        marker_size_layout.addWidget(self.marker_size_slider, 1)

        self.marker_size_spinbox = QDoubleSpinBox()
        self.marker_size_spinbox.setRange(2.0, 20.0)
        self.marker_size_spinbox.setSingleStep(0.5)
        self.marker_size_spinbox.setFixedWidth(70)
        marker_size_layout.addWidget(self.marker_size_spinbox)

        marker_layout.addLayout(marker_size_layout)
        layout.addWidget(marker_group)

        # === 軸設定 ===
        axis_group = QGroupBox("軸設定")
        axis_layout = QVBoxLayout(axis_group)

        # タイトル
        title_layout = QHBoxLayout()
        title_layout.addWidget(QLabel("タイトル:"))
        self.title_edit = QLineEdit()
        title_layout.addWidget(self.title_edit, 1)
        axis_layout.addLayout(title_layout)

        # X軸ラベル
        xlabel_layout = QHBoxLayout()
        xlabel_layout.addWidget(QLabel("X軸:"))
        self.xlabel_edit = QLineEdit()
        xlabel_layout.addWidget(self.xlabel_edit, 1)
        axis_layout.addLayout(xlabel_layout)

        # Y軸ラベル
        ylabel_layout = QHBoxLayout()
        ylabel_layout.addWidget(QLabel("Y軸:"))
        self.ylabel_edit = QLineEdit()
        ylabel_layout.addWidget(self.ylabel_edit, 1)
        axis_layout.addLayout(ylabel_layout)

        # フォントサイズ
        fontsize_layout = QHBoxLayout()
        fontsize_layout.addWidget(QLabel("タイトル文字:"))
        self.title_fontsize_spin = QSpinBox()
        self.title_fontsize_spin.setRange(8, 24)
        self.title_fontsize_spin.setFixedWidth(60)
        fontsize_layout.addWidget(self.title_fontsize_spin)
        fontsize_layout.addStretch()
        axis_layout.addLayout(fontsize_layout)

        label_fontsize_layout = QHBoxLayout()
        label_fontsize_layout.addWidget(QLabel("ラベル文字:"))
        self.label_fontsize_spin = QSpinBox()
        self.label_fontsize_spin.setRange(8, 20)
        self.label_fontsize_spin.setFixedWidth(60)
        label_fontsize_layout.addWidget(self.label_fontsize_spin)
        label_fontsize_layout.addStretch()
        axis_layout.addLayout(label_fontsize_layout)

        tick_fontsize_layout = QHBoxLayout()
        tick_fontsize_layout.addWidget(QLabel("目盛り文字:"))
        self.tick_fontsize_spin = QSpinBox()
        self.tick_fontsize_spin.setRange(6, 16)
        self.tick_fontsize_spin.setFixedWidth(60)
        tick_fontsize_layout.addWidget(self.tick_fontsize_spin)
        tick_fontsize_layout.addStretch()
        axis_layout.addLayout(tick_fontsize_layout)

        layout.addWidget(axis_group)

        # === グリッド ===
        grid_group = QGroupBox("グリッド")
        grid_layout = QVBoxLayout(grid_group)

        self.grid_checkbox = QCheckBox("グリッドを表示")
        grid_layout.addWidget(self.grid_checkbox)

        alpha_layout = QHBoxLayout()
        alpha_layout.addWidget(QLabel("透明度:"))

        self.alpha_slider = QSlider(Qt.Horizontal)
        self.alpha_slider.setRange(0, 100)
        alpha_layout.addWidget(self.alpha_slider, 1)

        self.alpha_label = QLabel("0.30")
        self.alpha_label.setFixedWidth(40)
        alpha_layout.addWidget(self.alpha_label)

        grid_layout.addLayout(alpha_layout)
        layout.addWidget(grid_group)

        # === エクスポート ===
        export_group = QGroupBox("エクスポート")
        export_layout = QVBoxLayout(export_group)

        self.export_json_button = QPushButton("JSONで保存...")
        export_layout.addWidget(self.export_json_button)

        self.export_code_button = QPushButton("Pythonコードをコピー")
        export_layout.addWidget(self.export_code_button)

        layout.addWidget(export_group)

        # スペーサー
        layout.addStretch()

        scroll.setWidget(container)

        # メインレイアウト
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

        # 幅を固定
        self.setFixedWidth(300)

    def _connect_signals(self):
        """シグナルを接続"""
        # 線の選択
        self.line_combo.currentIndexChanged.connect(self._on_line_selected)
        self.add_line_button.clicked.connect(self._on_add_line)
        self.remove_line_button.clicked.connect(self._on_remove_line)

        # 線のスタイル
        self.color_button.color_changed.connect(self._on_color_changed)
        self.width_slider.valueChanged.connect(self._on_width_slider_changed)
        self.width_spinbox.valueChanged.connect(self._on_width_spinbox_changed)
        self.style_combo.currentIndexChanged.connect(self._on_line_style_changed)

        # マーカー
        self.marker_checkbox.stateChanged.connect(self._on_marker_visible_changed)
        self.marker_combo.currentIndexChanged.connect(self._on_marker_type_changed)
        self.marker_size_slider.valueChanged.connect(self._on_marker_size_slider_changed)
        self.marker_size_spinbox.valueChanged.connect(self._on_marker_size_spinbox_changed)

        # 軸設定
        self.title_edit.textChanged.connect(self._on_title_changed)
        self.xlabel_edit.textChanged.connect(self._on_xlabel_changed)
        self.ylabel_edit.textChanged.connect(self._on_ylabel_changed)
        self.title_fontsize_spin.valueChanged.connect(self._on_title_fontsize_changed)
        self.label_fontsize_spin.valueChanged.connect(self._on_label_fontsize_changed)
        self.tick_fontsize_spin.valueChanged.connect(self._on_tick_fontsize_changed)

        # グリッド
        self.grid_checkbox.stateChanged.connect(self._on_grid_changed)
        self.alpha_slider.valueChanged.connect(self._on_alpha_changed)

        # エクスポート
        self.export_json_button.clicked.connect(self._export_json)
        self.export_code_button.clicked.connect(self._export_code)

    def _update_ui_from_style(self):
        """スタイルからUIを更新"""
        self._updating_ui = True

        # 線のコンボボックス更新
        self.line_combo.clear()
        for i, line in enumerate(self._style.lines):
            self.line_combo.addItem(line.name)

        if self._current_line_index >= len(self._style.lines):
            self._current_line_index = len(self._style.lines) - 1
        self.line_combo.setCurrentIndex(self._current_line_index)

        # 削除ボタンの有効/無効
        self.remove_line_button.setEnabled(len(self._style.lines) > 1)

        # 現在の線のスタイルを反映
        self._update_line_ui()

        # 軸設定
        self.title_edit.setText(self._style.title)
        self.xlabel_edit.setText(self._style.xlabel)
        self.ylabel_edit.setText(self._style.ylabel)
        self.title_fontsize_spin.setValue(self._style.title_fontsize)
        self.label_fontsize_spin.setValue(self._style.label_fontsize)
        self.tick_fontsize_spin.setValue(self._style.tick_fontsize)

        # グリッド
        self.grid_checkbox.setChecked(self._style.grid_visible)
        self.alpha_slider.setValue(int(self._style.grid_alpha * 100))
        self.alpha_label.setText(f"{self._style.grid_alpha:.2f}")

        self._updating_ui = False

    def _update_line_ui(self):
        """現在選択中の線のUIを更新"""
        if self._current_line_index >= len(self._style.lines):
            return

        line = self._style.lines[self._current_line_index]

        # 色
        self.color_button.color = line.color

        # 太さ
        self.width_slider.setValue(int(line.width * 10))
        self.width_spinbox.setValue(line.width)

        # スタイル
        styles = ["solid", "dashed", "dotted", "dashdot"]
        if line.style in styles:
            self.style_combo.setCurrentIndex(styles.index(line.style))

        # マーカー
        self.marker_checkbox.setChecked(line.marker_visible)
        if line.marker_type in MARKER_CODE_TO_DISPLAY:
            display_name = MARKER_CODE_TO_DISPLAY[line.marker_type]
            index = list(MARKER_DISPLAY_MAP.keys()).index(display_name)
            self.marker_combo.setCurrentIndex(index)
        self.marker_size_slider.setValue(int(line.marker_size * 10))
        self.marker_size_spinbox.setValue(line.marker_size)

    def _current_line(self) -> LineStyle:
        """現在選択中の線を取得"""
        if 0 <= self._current_line_index < len(self._style.lines):
            return self._style.lines[self._current_line_index]
        return self._style.lines[0] if self._style.lines else LineStyle()

    def _emit_style_changed(self):
        """スタイル変更シグナルを発行"""
        if not self._updating_ui:
            self.style_changed.emit(self._style)

    # === 線の選択 ===
    def _on_line_selected(self, index: int):
        if index >= 0 and not self._updating_ui:
            self._current_line_index = index
            self._updating_ui = True
            self._update_line_ui()
            self._updating_ui = False

    def _on_add_line(self):
        new_line = self._style.add_line()
        self._current_line_index = len(self._style.lines) - 1
        self._update_ui_from_style()
        self._emit_style_changed()

    def _on_remove_line(self):
        if self._style.remove_line(self._current_line_index):
            if self._current_line_index >= len(self._style.lines):
                self._current_line_index = len(self._style.lines) - 1
            self._update_ui_from_style()
            self._emit_style_changed()

    # === 線のスタイル ===
    def _on_color_changed(self, color: str):
        self._current_line().color = color
        self._emit_style_changed()

    def _on_width_slider_changed(self, value: int):
        width = value / 10.0
        self.width_spinbox.blockSignals(True)
        self.width_spinbox.setValue(width)
        self.width_spinbox.blockSignals(False)
        self._current_line().width = width
        self._emit_style_changed()

    def _on_width_spinbox_changed(self, value: float):
        self.width_slider.blockSignals(True)
        self.width_slider.setValue(int(value * 10))
        self.width_slider.blockSignals(False)
        self._current_line().width = value
        self._emit_style_changed()

    def _on_line_style_changed(self, index: int):
        styles = ["solid", "dashed", "dotted", "dashdot"]
        if 0 <= index < len(styles):
            self._current_line().style = styles[index]
            self._emit_style_changed()

    # === マーカー ===
    def _on_marker_visible_changed(self, state: int):
        self._current_line().marker_visible = state == Qt.Checked
        self._emit_style_changed()

    def _on_marker_type_changed(self, index: int):
        keys = list(MARKER_DISPLAY_MAP.keys())
        if 0 <= index < len(keys):
            display_name = keys[index]
            self._current_line().marker_type = MARKER_DISPLAY_MAP[display_name]
            self._emit_style_changed()

    def _on_marker_size_slider_changed(self, value: int):
        size = value / 10.0
        self.marker_size_spinbox.blockSignals(True)
        self.marker_size_spinbox.setValue(size)
        self.marker_size_spinbox.blockSignals(False)
        self._current_line().marker_size = size
        self._emit_style_changed()

    def _on_marker_size_spinbox_changed(self, value: float):
        self.marker_size_slider.blockSignals(True)
        self.marker_size_slider.setValue(int(value * 10))
        self.marker_size_slider.blockSignals(False)
        self._current_line().marker_size = value
        self._emit_style_changed()

    # === 軸設定 ===
    def _on_title_changed(self, text: str):
        self._style.title = text
        self._emit_style_changed()

    def _on_xlabel_changed(self, text: str):
        self._style.xlabel = text
        self._emit_style_changed()

    def _on_ylabel_changed(self, text: str):
        self._style.ylabel = text
        self._emit_style_changed()

    def _on_title_fontsize_changed(self, value: int):
        self._style.title_fontsize = value
        self._emit_style_changed()

    def _on_label_fontsize_changed(self, value: int):
        self._style.label_fontsize = value
        self._emit_style_changed()

    def _on_tick_fontsize_changed(self, value: int):
        self._style.tick_fontsize = value
        self._emit_style_changed()

    # === グリッド ===
    def _on_grid_changed(self, state: int):
        self._style.grid_visible = state == Qt.Checked
        self._emit_style_changed()

    def _on_alpha_changed(self, value: int):
        alpha = value / 100.0
        self._style.grid_alpha = alpha
        self.alpha_label.setText(f"{alpha:.2f}")
        self._emit_style_changed()

    # === エクスポート ===
    def _export_json(self):
        """JSONファイルにエクスポート"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "スタイルを保存", "plot_style.json", "JSON Files (*.json)"
        )
        if filepath:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(self._style.to_json())
            QMessageBox.information(self, "保存完了", f"保存しました:\n{filepath}")

    def _export_code(self):
        """Pythonコードをクリップボードにコピー"""
        from PySide6.QtWidgets import QApplication

        # 複数線対応のコード生成
        lines_code = []
        for i, line in enumerate(self._style.lines):
            kwargs = line.to_plot_kwargs()
            lines_code.append(f"# Line {i + 1}: {line.name}")
            lines_code.append(f"plt.plot(x, y{i + 1}, **{kwargs})")

        code = f'''import matplotlib.pyplot as plt
import numpy as np

# データ準備
x = np.linspace(0, 2 * np.pi, 100)
'''

        # データ生成コード
        for i, line in enumerate(self._style.lines):
            func = line.data_func
            if func == "sin":
                code += f"y{i + 1} = np.sin(x)  # {line.name}\n"
            elif func == "cos":
                code += f"y{i + 1} = np.cos(x)  # {line.name}\n"
            elif func == "sin2x":
                code += f"y{i + 1} = np.sin(2 * x)  # {line.name}\n"
            elif func == "cos2x":
                code += f"y{i + 1} = np.cos(2 * x)  # {line.name}\n"

        code += "\n# プロット\n"
        code += "fig, ax = plt.subplots()\n\n"

        for i, line in enumerate(self._style.lines):
            kwargs = line.to_plot_kwargs()
            code += f"ax.plot(x, y{i + 1}, **{kwargs})\n"

        code += f'''
# 軸設定
ax.set_title("{self._style.title}", fontsize={self._style.title_fontsize})
ax.set_xlabel("{self._style.xlabel}", fontsize={self._style.label_fontsize})
ax.set_ylabel("{self._style.ylabel}", fontsize={self._style.label_fontsize})
ax.tick_params(axis='both', labelsize={self._style.tick_fontsize})
ax.grid({self._style.grid_visible}, alpha={self._style.grid_alpha})
'''

        if len(self._style.lines) > 1:
            code += "ax.legend()\n"

        code += "\nplt.tight_layout()\nplt.show()\n"

        QApplication.clipboard().setText(code)
        QMessageBox.information(self, "コピー完了", "Pythonコードをクリップボードにコピーしました")

    @property
    def current_style(self) -> PlotStyle:
        return self._style
