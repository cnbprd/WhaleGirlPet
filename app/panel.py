# -*- coding: utf-8 -*-
"""控制面板：养成数值、投喂、换装、大小、定时任务、提醒、聊天、打工任务、AI 后端、音频与自主行动。"""
import datetime
import os

from PySide6.QtCore import Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QPixmap
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFileDialog, QFormLayout,
                               QGridLayout, QGroupBox, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QListWidgetItem,
                               QPushButton, QScrollArea, QSizeGrip, QSlider,
                               QStackedWidget, QTabWidget, QTableWidgetItem,
                               QSpinBox, QTextEdit, QVBoxLayout, QWidget)

import ambient
import migrate
import models_catalog
import panel_v2
import paths
import persona as pers
import theme
import voice_tweak
from api_access_ui import ApiAccessCard
from paths import (APP_VERSION, AUDIO_ACTIONS, AUDIO_ACTION_LABELS,
                   FORM_LABELS, SIZE_LEVELS, SKINS)
from state import SNACKS
from tasks import TASK_DEFS


def local_llm_status_text(info: dict) -> str:
    """本地模型状态文案（v3.0.27 统一口径：可启动但没有加载）。"""
    info = info or {}
    if info.get("running"):
        return "运行中"
    if info.get("available"):
        return "可启动（没有加载）"
    return "还没装本地模型（不影响使用，聊天走云端或台词）"


class _VoiceListWorker(QThread):
    """后台拉取微软 Edge TTS 音色库（联网，不能阻塞界面）。"""
    got = Signal(list)
    err = Signal(str)

    def run(self):  # noqa: D102
        try:
            import asyncio

            import edge_tts
            voices = asyncio.run(edge_tts.list_voices())
            self.got.emit(list(voices or []))
        except Exception as e:  # noqa: BLE001
            self.err.emit(str(e)[:140])


class ControlPanel(QWidget):
    # v2.9.9：关于页展示的仓库地址，一处改全局生效
    REPO_URL = "https://github.com/cnbprd/WhaleGirlPet"

    def __init__(self, controller):
        super().__init__()
        self.ctl = controller
        self.setWindowTitle("设置")
        # v2.9.9：控制面板的窗口/任务栏图标换成 Q 版大肥鱼方形头像
        try:
            icon = QIcon(paths.asset_path(os.path.join("ui", "pet_flat.ico")))
            if not icon.isNull():
                self.setWindowIcon(icon)
        except Exception:  # noqa: BLE001
            pass
        self.setObjectName("PanelRoot")
        # v3.0.0：窗口可自由拖动边缘缩放（去掉原来的 560×700 固定观感，只留最小尺寸）
        self.resize(660, 820)
        self.setMinimumSize(520, 560)
        # v3.0.23（第 6 条）：不再置顶，其他窗口可以正常盖到设置窗口前面
        self.setWindowFlags(Qt.Window)
        # 右下角补一个抓手，边框不可见时也能一眼看到能拖大拖小
        self._size_grip = QSizeGrip(self)
        self._size_grip.setFixedSize(16, 16)
        self._size_grip.setToolTip("拖动这里可以调整窗口大小")
        # 主题在 tabs 建完后再套（apply_theme 还要改聊天区等内联样式）

        # v2.9.3 macOS 风格：左侧 QListWidget 侧边栏 + 右侧 QStackedWidget 内容区
        # （QTabWidget 的 West 模式会把中文标签挤成竖排、宽度又不可控，换成列表侧栏）
        pages = [
            (panel_v2.tab_account(self), "账号状态"),
            (self._scrollable(self._tab_status()), "养成"),   # 打工已并入本页（第 5 条）
            (self._tab_chat(), "聊天"),
            (self._tab_pet_behavior(), "桌宠行为"),
            # v2.9.8：专注计时/提醒与定时任务合并，统一叫「定时任务」
            (self._tab_remind(), "定时任务"),
            (self._tab_wake(), "语音唤醒"),
            (panel_v2.tab_voice(self), "音频库"),
            (self._tab_store(), "储存位置"),
            (self._tab_ambient(), "天气资讯"),
            (self._scrollable(self._tab_settings()), "自定义模型"),
            (panel_v2.tab_security(self), "安全体检"),
            (self._scrollable(self._tab_about()), "关于与更新"),
        ]
        self.side = QListWidget()
        self.side.setObjectName("SideBar")
        self.side.setFixedWidth(138)
        self.side.setFocusPolicy(Qt.NoFocus)
        self.side.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.side.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.stack = QStackedWidget()
        for page, label in pages:
            self.side.addItem(QListWidgetItem(label))
            self.stack.addWidget(page)
        self.side.currentRowChanged.connect(self.stack.setCurrentIndex)
        # v3.0.21：外部用 tabs.setCurrentIndex 切页时侧栏也要跟着高亮，
        # 否则代码切页后左侧还停在「养成」，用户看不出自己在哪一页（目检发现）
        self.stack.currentChanged.connect(self.side.setCurrentRow)
        self.stack.currentChanged.connect(self._on_page_changed)
        self.side.setCurrentRow(0)
        # 外部（shot_panel 等）按 tabs.setCurrentIndex / tabs.widget 访问，QStackedWidget 同名接口兼容
        self.tabs = self.stack

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 8, 10, 10)
        head = QHBoxLayout()
        head.setContentsMargins(12, 4, 12, 2)
        title = QLabel("鲸鱼娘桌宠")
        title.setObjectName("PanelTitle")
        # v2.9.8：页面内容变高后，root 布局会把标题行压成一条缝（实测截图里字被切）
        title.setFixedHeight(24)
        ver = QLabel(f"v{APP_VERSION}")
        ver.setFixedHeight(20)
        ver.setObjectName("PanelVer")
        # v2.9.9：标题左边挂一个小头像，一眼认出是大肥鱼（原来只有一行字）
        avatar = QLabel()
        avatar.setFixedSize(22, 22)
        avatar.setScaledContents(True)
        pm_head = QPixmap(paths.asset_path(os.path.join("ui", "pet_head_256.png")))
        if not pm_head.isNull():
            avatar.setPixmap(pm_head)
            head.addWidget(avatar)
        head.addWidget(title)
        head.addStretch()
        head.addWidget(ver)
        root.addLayout(head)
        body = QHBoxLayout()
        body.setSpacing(10)
        body.setContentsMargins(0, 0, 0, 0)
        body.addWidget(self.side)
        body.addWidget(self.stack, 1)
        root.addLayout(body)
        # 构造时不套 refresh：open_panel() 后面会统一 refresh 一次（原来这里白刷一遍，2 秒）
        self.apply_theme(refresh=False)

        # v3.0.0：历史气泡延迟到布局完成后再加载——构造时 viewport 宽度还是 0，
        # 会按 200px 把长句子压窄裁掉。
        QTimer.singleShot(0, self._load_history_safe)

    def _on_page_changed(self, idx: int):
        """v3.0.23（第 7 条）：切到聊天页/刚打开面板时，直接停在最新一条。"""
        try:
            label = self.side.item(idx).text()
            if label == "聊天":
                QTimer.singleShot(0, self._scroll_chat_bottom)
                QTimer.singleShot(150, self._scroll_chat_bottom)
            elif label == "天气资讯":
                # 懒加载：只在用户真的切到天气页时联网，避免构造面板就起 QThread。
                QTimer.singleShot(0, self._load_weather)
        except Exception:  # noqa: BLE001
            pass

    def _load_history_safe(self):
        if getattr(self, "_history_loaded", False):
            return
        self._history_loaded = True
        try:
            self.load_chat_history()
        except Exception:  # noqa: BLE001
            pass
        # 历史灌完再贴底（那时 viewport 才有真实高度）
        QTimer.singleShot(0, self._scroll_chat_bottom)
        QTimer.singleShot(200, self._scroll_chat_bottom)

    def showEvent(self, ev):  # noqa: N802
        super().showEvent(ev)
        if not getattr(self, "_history_loaded", False):
            # 历史加载会从 chat_log.jsonl 读到隐藏期间的条目，先丢掉内存里的 pending，避免双份。
            self._pending_chat = []
            QTimer.singleShot(0, self._load_history_safe)
        else:
            self._flush_pending_chat()
        QTimer.singleShot(0, self._scroll_chat_bottom)
        QTimer.singleShot(180, self._scroll_chat_bottom)
        QTimer.singleShot(500, self._scroll_chat_bottom)

    def changeEvent(self, ev):  # noqa: N802
        super().changeEvent(ev)
        # 最小化期间到达的消息，布局高度不会更新；恢复时补一次滚底。
        from PySide6.QtCore import QEvent
        if ev.type() == QEvent.WindowStateChange and not self.isMinimized():
            # 最小化时 append_chat 会把气泡压进 _pending_chat；恢复时要补画。
            if self._pending_chat:
                self._flush_pending_chat()
            QTimer.singleShot(0, self._scroll_chat_bottom)
            QTimer.singleShot(180, self._scroll_chat_bottom)
            QTimer.singleShot(500, self._scroll_chat_bottom)

    def shutdown_workers(self):
        """退出前收掉面板起的 QThread。

        天气/资讯/音色库线程都是联网阻塞型，不在事件循环里跑；如果 Python
        退出时 QThread 还在运行，Qt 会直接 0xC0000409。这里先等，等不到再强停。
        """
        for attr in ("_weather_worker", "_news_worker", "_vl_worker", "mig_thread"):
            w = getattr(self, attr, None)
            if w is None or not w.isRunning():
                continue
            try:
                w.quit()
            except Exception:  # noqa: BLE001
                pass
            if not w.wait(1200):
                try:
                    w.terminate()
                    w.wait(500)
                except Exception:  # noqa: BLE001
                    pass

    def closeEvent(self, ev):  # noqa: N802
        self.shutdown_workers()
        super().closeEvent(ev)

    def resizeEvent(self, ev):  # noqa: N802
        super().resizeEvent(ev)
        grip = getattr(self, "_size_grip", None)
        if grip is not None:
            grip.move(self.width() - grip.width() - 2, self.height() - grip.height() - 2)
            grip.raise_()

    def apply_theme(self, refresh: bool = True):
        """按 config["theme"]（auto/light/dark）套整套配色，包括写死颜色的聊天区。

        v2.9.9：同一套主题不重复套。全局 setStyleSheet 会递归 re-polish 上百个控件，
        实测一次 0.29s；打开面板时如果主题没变就跳过，省掉这段。
        """
        mode = self.ctl.config.get("theme", theme.DEFAULT)
        if getattr(self, "_theme_mode", None) == mode:
            return
        self._theme_mode = mode
        self.setStyleSheet(theme.load_qss(mode))
        pal = theme.palette(mode)
        for name, style in (
            ("chat_scroll",
             f"QScrollArea{{background:{pal['chat_bg']};border:1px solid {pal['chat_border']};"
             f"border-radius:10px;}}QWidget#ChatBox{{background:{pal['chat_bg']};}}"),
            ("chat_input",
             f"QTextEdit{{background:{pal['input_bg']};border:1px solid {pal['input_border']};"
             f"border-radius:8px;padding:5px;}}"),
            ("chat_status", f"color:{pal['sub']};font-size:11px;"),
        ):
            widget = getattr(self, name, None)
            if widget is not None:
                try:
                    widget.setStyleSheet(style)
                except Exception:
                    pass
        self.refresh() if refresh else None
        # v3.0.23：API 卡片原来写死紫粉配色，跟着主题一起换
        try:
            if hasattr(self, "api_card"):
                self.api_card.apply_theme()
        except Exception:  # noqa: BLE001
            pass

    # ---------- 养成页 ----------
    def _tab_status(self):
        root = QWidget()
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        # v3.0.25：养成主页面 / 打工任务二级页，同一个面板内切换
        self.status_stack = QStackedWidget()
        outer.addWidget(self.status_stack)

        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)

        name_row = QHBoxLayout()
        name_row.addWidget(QLabel("名字："))
        # v3.0.0：平时只显示名字文本，输入框和保存按钮都藏着；点「修改」才露出来
        self.lbl_name = QLabel()
        self.lbl_name.setObjectName("PetNameText")
        self.lbl_name.setStyleSheet("font-size:15px;font-weight:bold;")
        name_row.addWidget(self.lbl_name, 1)
        self.ed_name = QLineEdit()
        self.ed_name.setMaxLength(12)
        self.ed_name.hide()
        name_row.addWidget(self.ed_name, 1)
        self.btn_name_edit = QPushButton("修改")
        self.btn_name_edit.setFixedWidth(58)
        self.btn_name_edit.clicked.connect(self._on_name_edit)
        self.btn_name_save = QPushButton("保存")
        self.btn_name_save.setFixedWidth(58)
        self.btn_name_save.setEnabled(False)
        self.btn_name_save.hide()
        self.btn_name_save.clicked.connect(self._on_name_save)
        name_row.addWidget(self.btn_name_edit)
        name_row.addWidget(self.btn_name_save)
        lay.addLayout(name_row)

        self.lbl_level = QLabel()
        self.lbl_coins = QLabel()
        lay.addWidget(self.lbl_level)
        lay.addWidget(self.lbl_coins)

        # v2.9.6：性格只从聊天里长，这里只显示不给改
        self.lbl_trait = QLabel("")
        self.lbl_trait.setWordWrap(True)
        self.lbl_trait.setStyleSheet("color:#888;font-size:11px;")
        lay.addWidget(self.lbl_trait)

        self.bar_hunger = self._add_bar(lay, "饱食度")
        self.bar_thirst = self._add_bar(lay, "水分")
        self.bar_mood = self._add_bar(lay, "心情")
        self.bar_intimacy = self._add_bar(lay, "亲密度")

        # v2.9.7：动作与投喂从面板上撤掉（她会自己随机动、饿了会讨），只留三个入口
        tip = QLabel("动作和零食不再摆在面板上：动作她自己随机做，饿了会跟你讨。下面是三个快捷入口。")
        tip.setWordWrap(True)
        tip.setStyleSheet("color:#888;font-size:11px;")
        lay.addWidget(tip)
        row_entry = QHBoxLayout()
        row_entry.setSpacing(6)
        btn_bag = QPushButton("背包")
        btn_bag.clicked.connect(lambda: self.ctl.open_backpack())
        row_entry.addWidget(btn_bag)
        btn_shop = QPushButton("零食商城")
        btn_shop.clicked.connect(lambda: self.ctl.open_shop())
        row_entry.addWidget(btn_shop)
        btn_work = QPushButton("去打工")
        btn_work.clicked.connect(lambda: self.ctl.open_task_page())
        row_entry.addWidget(btn_work)
        lay.addLayout(row_entry)

        # v3.0.25：打工任务不再摊在主页面，收进「去打工」的二级页
        task_hint = QLabel("打工任务收进「去打工」二级页，点上面的按钮进去。")
        task_hint.setWordWrap(True)
        task_hint.setStyleSheet("color:#888;font-size:11px;")
        lay.addWidget(task_hint)
        work_card = QLabel(
            f"打工任务 {len(TASK_DEFS)} 个：学习、满屏跑腿、摸鱼休息、清理垃圾、擦桌子、做家务。\n"
            "完成后结算金币和经验；改写类任务会先问过你，清理只动临时目录。")
        work_card.setWordWrap(True)
        work_card.setStyleSheet(
            "background:#101826;border:1px solid #24344d;border-radius:10px;"
            "padding:12px;color:#9fb3c8;font-size:12px;line-height:150%;")
        lay.addWidget(work_card)
        lay.addStretch()
        self.status_stack.addWidget(page)

        task_page = QWidget()
        tlay = QVBoxLayout(task_page)
        tlay.setContentsMargins(0, 0, 0, 0)
        back_row = QHBoxLayout()
        btn_back = QPushButton("← 返回养成")
        btn_back.setFixedWidth(112)
        btn_back.clicked.connect(lambda: self.show_status_page(0))
        back_row.addWidget(btn_back)
        back_row.addStretch()
        tlay.addLayout(back_row)
        head_task = QLabel("打工任务")
        head_task.setStyleSheet("font-weight:600;font-size:14px;")
        tlay.addWidget(head_task)
        tlay.addWidget(self._tab_tasks(embed=True))
        tlay.addStretch()
        self.status_stack.addWidget(task_page)

        self.status_stack.setCurrentIndex(0)
        return root

    def show_status_page(self, idx: int):
        """0 = 养成主页面，1 = 打工任务二级页。"""
        try:
            self.status_stack.setCurrentIndex(1 if int(idx) else 0)
        except Exception:  # noqa: BLE001
            pass

    def _on_name_edit(self):
        """进入编辑态：露出输入框，藏起名字文本。"""
        self.ed_name.setText(self.ctl.get_name())
        self.lbl_name.hide()
        self.ed_name.show()
        self.ed_name.setReadOnly(False)
        self.ed_name.setFocus()
        self.ed_name.selectAll()
        self._name_editing = True
        self.btn_name_edit.setEnabled(False)
        self.btn_name_save.setEnabled(True)
        self.btn_name_save.show()

    def _on_name_save(self):
        """保存后收回输入框，只留名字文本。"""
        name = self.ed_name.text().strip()
        if name:
            self.ctl.set_name(name)
        else:
            self.ed_name.setText(self.ctl.get_name())
        self._name_editing = False
        self.ed_name.hide()
        self.btn_name_save.hide()
        self.btn_name_edit.setEnabled(True)
        self.btn_name_save.setEnabled(False)
        self.lbl_name.setText(self.ctl.get_name())
        self.lbl_name.show()

    def _add_bar(self, lay, name):
        bar = QLabel()
        lay.addWidget(bar)
        bar.setProperty("name", name)
        return bar

    # ---------- 打工页 ----------
    def _tab_tasks(self, embed: bool = False):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("打工任务：完成后结算金币与经验；学习任务联网取知识点，清理任务只动临时目录。"))

        self.task_rows = {}
        for key, defn in TASK_DEFS.items():
            box = QGroupBox(f"{defn['name']}（{defn['coins']} 金币 / {defn['exp']} 经验）")
            bl = QVBoxLayout(box)
            bl.addWidget(QLabel(defn["desc"]))
            row = QHBoxLayout()
            prog = QLabel("未开始")
            btn = QPushButton("开始")
            btn.clicked.connect(lambda _=False, k=key: self._task_button(k))
            row.addWidget(prog)
            row.addStretch()
            row.addWidget(btn)
            bl.addLayout(row)
            lay.addWidget(box)
            self.task_rows[key] = {"prog": prog, "btn": btn, "def": defn}

        lay.addWidget(QLabel("学习知识点："))
        self.task_fact = QTextEdit()
        self.task_fact.setReadOnly(True)
        self.task_fact.setMaximumHeight(70)
        lay.addWidget(self.task_fact)

        # v2.9.7：零食商城挂在打工模块里（赚的金币直接能花）
        row_shop = QHBoxLayout()
        row_shop.setSpacing(6)
        btn_shop = QPushButton("零食商城")
        btn_shop.clicked.connect(lambda: self.ctl.open_shop())
        row_shop.addWidget(btn_shop)
        btn_bag = QPushButton("打开背包")
        btn_bag.clicked.connect(lambda: self.ctl.open_backpack())
        row_shop.addWidget(btn_bag)
        tip_shop = QLabel("赚的金币在这里花，价格按打工收入定的，不会乱涨。")
        tip_shop.setStyleSheet("color:#888;font-size:11px;")
        row_shop.addWidget(tip_shop, 1)
        lay.addLayout(row_shop)
        if not embed:
            lay.addStretch()
        return w

    def _task_button(self, key: str):
        active = self.ctl.task_state()
        if active and active["key"] == key:
            self.ctl.cancel_task()
        elif active is None:
            self.ctl.start_task(key)

    def refresh_tasks(self):
        active = self.ctl.task_state()
        for key, row in self.task_rows.items():
            if active and active["key"] == key:
                row["btn"].setText("取消")
                row["prog"].setText(f"进行中… 剩余 {active['left']} 秒")
                for k2, r2 in self.task_rows.items():
                    if k2 != key:
                        r2["btn"].setEnabled(False)
            else:
                row["btn"].setText("开始")
                row["prog"].setText("未开始")
                row["btn"].setEnabled(active is None)

    def set_task_fact(self, text: str):
        self.task_fact.setPlainText(text)

    # ---------- 更新 ----------
    def _check_update(self):
        url = self.ed_update_url.text().strip()
        self.ctl.config["update_url"] = url
        self.ctl.save_config()
        self.ctl.check_update()

    def set_update_status(self, text: str):
        self.lbl_update.setText(text)

    # ---------- 提醒页 ----------
    def _tab_remind(self):
        """v3.0.0：专注计时并进「日常提醒」，下面整块「定时任务」吃掉剩余高度。"""
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(8)

        box2 = QGroupBox("日常提醒")
        r2 = QVBoxLayout(box2)
        r2.setSpacing(6)
        # ---- 专注计时（已合并进来） ----
        self.lbl_tomato = QLabel("专注计时：未开始")
        self.lbl_tomato.setStyleSheet("font-size:15px;font-weight:bold;")
        r2.addWidget(self.lbl_tomato)
        row = QHBoxLayout()
        for mins in (25, 45, 60):
            b = QPushButton(f"{mins} 分钟")
            b.clicked.connect(lambda _=False, m=mins: self.ctl.start_tomato(m))
            row.addWidget(b)
        self.btn_tomato_stop = QPushButton("停止")
        self.btn_tomato_stop.clicked.connect(self.ctl.stop_tomato)
        row.addWidget(self.btn_tomato_stop)
        r2.addLayout(row)
        r2.addSpacing(4)
        self.chk_water = QCheckBox("喝水提醒（每 45 分钟）")
        self.chk_sedentary = QCheckBox("久坐提醒（每 60 分钟）")
        self.chk_sound = QCheckBox("音效 / 音频")
        self.chk_water.toggled.connect(self.ctl.toggle_water)
        self.chk_sedentary.toggled.connect(self.ctl.toggle_sedentary)
        self.chk_sound.toggled.connect(self.ctl.toggle_sound)
        r2.addWidget(self.chk_water)
        r2.addWidget(self.chk_sedentary)
        r2.addWidget(self.chk_sound)
        # v2.9.7：碎碎念搬进「设置 → 桌宠行为」模块
        lay.addWidget(box2)

        # v2.9.8：原独立「定时任务」页整组并进来；v3.0.0 让它占满剩余空间
        box3 = QGroupBox("定时任务（到点她会开口提醒）")
        b3 = QVBoxLayout(box3)
        panel_v2.build_schedule(self, b3)
        lay.addWidget(box3, 1)
        return w

    # ---------- 聊天页 ----------
    def _tab_chat(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 6, 6, 6)

        # 顶部工具条：导出 / 清屏
        bar = QHBoxLayout()
        self.lbl_chat_hint = QLabel("聊天记录只存在本机")
        self.lbl_chat_hint.setStyleSheet("color:#7c869c;font-size:11px;")
        btn_exp = QPushButton("导出记录")
        btn_exp.setToolTip("把当前聊天导出为 Markdown / TXT 文件")
        btn_exp.clicked.connect(self.export_chat)
        btn_clear = QPushButton("清屏")
        btn_clear.clicked.connect(self.clear_chat)
        bar.addWidget(self.lbl_chat_hint)
        bar.addStretch(1)
        bar.addWidget(btn_exp)
        bar.addWidget(btn_clear)
        lay.addLayout(bar)

        self.chat_scroll = QScrollArea()
        self.chat_scroll.setWidgetResizable(True)
        self.chat_scroll.setStyleSheet(
            "QScrollArea{background:#131a26;border:1px solid #223046;border-radius:10px;}"
            "QWidget#ChatBox{background:#131a26;}")
        self.chat_box = QWidget()
        self.chat_box.setObjectName("ChatBox")
        self.chat_lay = QVBoxLayout(self.chat_box)
        self.chat_lay.setContentsMargins(8, 8, 8, 8)
        self.chat_lay.setSpacing(10)
        self.chat_lay.addStretch(1)
        self.chat_scroll.setWidget(self.chat_box)
        self._chat_log = []          # [{'t':.., 'role':.., 'text':.., 'attach':..}]
        self._pending_chat = []      # 面板隐藏时的聊天，等打开再一次性补气泡
        lay.addWidget(self.chat_scroll, 1)

        self.chat_status = QLabel("")
        self.chat_status.setStyleSheet("color:#888;font-size:11px;")
        lay.addWidget(self.chat_status)

        # 附件预览条（选好文件后显示，可取消）
        self.attach_bar = QHBoxLayout()
        self.lbl_attach = QLabel("")
        self.lbl_attach.setStyleSheet("color:#5fd0ff;font-size:11px;")
        self.btn_attach_x = QPushButton("×")
        self.btn_attach_x.setFixedWidth(26)
        self.btn_attach_x.clicked.connect(self._clear_attach)
        self.attach_bar.addWidget(self.lbl_attach, 1)
        self.attach_bar.addWidget(self.btn_attach_x)
        lay.addLayout(self.attach_bar)
        self._attach = []
        self._clear_attach()

        row = QHBoxLayout()
        self.btn_img = QPushButton("图片")
        self.btn_img.setToolTip("选一张图片发给鲸鱼娘（只在本机显示，不上传）")
        self.btn_img.clicked.connect(self._pick_images)
        self.btn_file = QPushButton("文件")
        self.btn_file.setToolTip("选任意文件发给鲸鱼娘（只记录路径，不上传内容）")
        self.btn_file.clicked.connect(self._pick_files)
        self.chat_input = QTextEdit()
        self.chat_input.setPlaceholderText("和鲸鱼娘说点什么……（Ctrl+Enter 发送）")
        self.chat_input.setFixedHeight(64)
        self.chat_input.setStyleSheet(
            "QTextEdit{background:#0f1621;border:1px solid #2a3b55;border-radius:8px;padding:5px;}")
        btn = QPushButton("发送")
        btn.setFixedWidth(58)
        btn.clicked.connect(self.send_chat)
        row.addWidget(self.btn_img)
        row.addWidget(self.btn_file)
        row.addWidget(self.chat_input, 1)
        row.addWidget(btn)
        lay.addLayout(row)
        self._install_chat_keys()
        return w

    def _install_chat_keys(self):
        """Ctrl+Enter 发送，Enter 换行。"""
        from PySide6.QtCore import QEvent, QObject

        class _Filter(QObject):
            def __init__(self, panel):
                super().__init__()
                self.panel = panel

            def eventFilter(self, obj, ev):
                if ev.type() == QEvent.KeyPress and obj is self.panel.chat_input:
                    if ev.key() in (Qt.Key_Return, Qt.Key_Enter) and ev.modifiers() & Qt.ControlModifier:
                        self.panel.send_chat()
                        return True
                return False

        self._chat_filter = _Filter(self)
        self.chat_input.installEventFilter(self._chat_filter)

    # ---------- 附件 ----------
    def _pick_images(self):
        types = "图片 (*.png *.jpg *.jpeg *.gif *.webp *.bmp);;所有文件 (*)"
        files, _ = QFileDialog.getOpenFileNames(self, "选图片", "", types)
        if files:
            self._set_attach(files)

    def _pick_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, "选文件", "", "所有文件 (*)")
        if files:
            self._set_attach(files)

    def _set_attach(self, files):
        self._attach = list(files)[:6]
        names = "、".join(os.path.basename(f) for f in self._attach)
        self.lbl_attach.setText("待发送：" + names)
        self.btn_attach_x.show()

    def _clear_attach(self):
        self._attach = []
        self.lbl_attach.setText("")
        self.btn_attach_x.hide()

    def send_chat(self):
        """面板发送：只清输入框，气泡与语义处理统一交给控制器（v3.0.0 修双发）。"""
        text = self.chat_input.toPlainText().strip()
        attach = list(self._attach)
        if not text and not attach:
            return
        self.chat_input.clear()
        self._clear_attach()
        self.ctl.send_chat(text, attach=attach)

    def clear_chat(self):
        self._chat_log = []
        self._pending_chat = []
        while self.chat_lay.count() > 1:
            item = self.chat_lay.takeAt(0)
            wdt = item.widget()
            if wdt is not None:
                wdt.setParent(None)
                wdt.deleteLater()
        self.chat_status.setText("已清屏（本地记录文件保留，导出仍可用）")

    def export_chat(self):
        if not self._chat_log:
            self.chat_status.setText("还没有可导出的聊天记录")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "导出聊天记录",
            os.path.join(os.path.expanduser("~"), "Desktop", "鲸鱼娘聊天记录.md"),
            "Markdown (*.md);;文本文件 (*.txt)")
        if not path:
            return
        try:
            lines = ["# 与鲸鱼娘的聊天记录", ""]
            for it in self._chat_log:
                who = "我" if it["role"] == "user" else self.ctl.get_name()
                extra = f" 〔附件：{os.path.basename(it['attach'])}〕" if it.get("attach") else ""
                lines.append(f"**[{it['t']}] {who}**{extra}")
                if it.get("text"):
                    lines.append(it["text"])
                lines.append("")
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
            self.chat_status.setText(f"已导出 {len(self._chat_log)} 条 → {path}")
        except OSError as e:
            self.chat_status.setText(f"导出失败：{e}")

    # ---------- 设置模块（v2.9.9：不再是页内子标签，改到左侧导航当独立页） ----------
    def _tab_about(self):
        """关于与更新：品牌区 + 源码与下载 + 帮助与维护。

        对齐 OpenWrite 的 About 布局（头像 / 名称 / 版本 / 一句话 + 分组条目），
        但不做 QQ 群、使用教程、加入社区；只留 Git 仓库、发布页、反馈与下载二维码。
        """
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(6, 10, 6, 6)
        lay.setSpacing(10)

        # ① 品牌区
        logo = QLabel()
        logo.setFixedSize(64, 64)
        logo.setScaledContents(True)
        pm_logo = QPixmap(paths.asset_path(os.path.join("ui", "about_logo.png")))
        if not pm_logo.isNull():
            logo.setPixmap(pm_logo)
        lay.addWidget(logo, 0, Qt.AlignHCenter)

        title = QLabel("鲸鱼娘桌宠")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:17px;font-weight:bold;")
        lay.addWidget(title)

        self.lbl_version = QLabel(f"版本 v{APP_VERSION}")
        self.lbl_version.setAlignment(Qt.AlignCenter)
        self.lbl_version.setStyleSheet("color:#8a8a8a;font-size:12px;")
        lay.addWidget(self.lbl_version)

        slogan = QLabel("你的桌面陪伴助手 · 聊天走本地模型")
        slogan.setAlignment(Qt.AlignCenter)
        slogan.setStyleSheet("color:#7a7a7a;font-size:11px;")
        lay.addWidget(slogan)

        # ② 源码与下载：三行入口 + 下载二维码
        box_src = QGroupBox("源码与下载")
        sv = QVBoxLayout(box_src)
        sv.setSpacing(4)
        for text, desc, url in (
            ("GitHub 仓库", "cnbprd / WhaleGirlPet", self.REPO_URL),
            ("版本发布页", "历史版本与安装包都在这", self.REPO_URL + "/releases"),
            ("问题反馈", "提个 Issue，我按条改", self.REPO_URL + "/issues"),
        ):
            row = QHBoxLayout()
            col = QVBoxLayout()
            col.setSpacing(0)
            t = QLabel(text)
            t.setStyleSheet("font-size:12px;")
            d = QLabel(desc)
            d.setStyleSheet("color:#7a7a7a;font-size:10px;")
            col.addWidget(t)
            col.addWidget(d)
            row.addLayout(col, 1)
            btn = QPushButton("打开")
            btn.setFixedWidth(56)
            btn.clicked.connect(lambda _=False, u=url: self._open_url(u))
            row.addWidget(btn)
            sv.addLayout(row)

        qr_row = QHBoxLayout()
        qr_row.setSpacing(10)
        qr = QLabel()
        qr.setFixedSize(132, 132)
        qr.setScaledContents(True)
        pm_qr = QPixmap(paths.asset_path(os.path.join("ui", "repo_qr.png")))
        if not pm_qr.isNull():
            qr.setPixmap(pm_qr)
        qr_row.addWidget(qr, 0, Qt.AlignCenter)
        tip = QLabel("手机扫一扫\n直接打开下载页\n挑最新版本装就行")
        tip.setStyleSheet("color:#7a7a7a;font-size:11px;")
        qr_row.addWidget(tip, 1)
        sv.addLayout(qr_row)
        lay.addWidget(box_src)

        # ③ 帮助与维护
        lay.addWidget(self._build_update_box())
        lay.addStretch()
        return page

    def _open_url(self, url: str):
        """用系统默认浏览器打开链接（Git 仓库 / 发布页 / Issue 都走这里）。"""
        QDesktopServices.openUrl(QUrl(url))

    def _open_log(self):
        """诊断日志：优先打开安装目录里的本地引擎日志，没有就打开数据目录。"""
        try:
            rt = paths.runtime_dir()
        except Exception:  # noqa: BLE001
            rt = ""
        for name in ("dafeiyu-server.log", "dafeiyu-server.err.log"):
            p = os.path.join(rt, name) if rt else ""
            if p and os.path.exists(p):
                QDesktopServices.openUrl(QUrl.fromLocalFile(p))
                return
        self._open_data_dir()

    def _tab_store(self):

        # ② 储存位置：展示位置 + 资料迁移
        box_store = QGroupBox("储存位置")
        sv = QVBoxLayout(box_store)
        sv.setSpacing(4)
        self.lbl_store = QLabel("")
        self.lbl_store.setWordWrap(True)
        self.lbl_store.setStyleSheet("color:#777;font-size:11px;")
        sv.addWidget(self.lbl_store)
        row_dir = QHBoxLayout()
        row_dir.setSpacing(6)
        self.ed_store = QLineEdit()
        self.ed_store.setPlaceholderText("换盘：先浏览选文件夹，再点「迁移到这里」")
        row_dir.addWidget(self.ed_store)
        btn_pick = QPushButton("浏览…")
        btn_pick.setFixedWidth(72)
        btn_pick.clicked.connect(self._pick_store_dir)
        row_dir.addWidget(btn_pick)
        sv.addLayout(row_dir)
        row_act = QHBoxLayout()
        row_act.setSpacing(6)
        self.btn_migrate = QPushButton("迁移到这里")
        self.btn_migrate.clicked.connect(self._migrate_store)
        row_act.addWidget(self.btn_migrate)
        self.btn_migrate_stop = QPushButton("停止迁移")
        self.btn_migrate_stop.setEnabled(False)
        self.btn_migrate_stop.clicked.connect(self._stop_migrate)
        row_act.addWidget(self.btn_migrate_stop)
        for text, slot in (("打开数据目录", self._open_data_dir),
                           ("迁回默认位置", self._reset_store)):
            b = QPushButton(text)
            b.clicked.connect(slot)
            row_act.addWidget(b)
        sv.addLayout(row_act)
        self.lbl_store_msg = QLabel("")
        self.lbl_store_msg.setWordWrap(True)
        self.lbl_store_msg.setStyleSheet("color:#2f6f4f;font-size:11px;")
        sv.addWidget(self.lbl_store_msg)
        return self._wrap_prefs(box_store)

    def _tab_wake(self):

        # ③ 语音唤醒：只做唤醒词修改与设置
        box_wake = QGroupBox("语音唤醒")
        wv = QVBoxLayout(box_wake)
        wv.setSpacing(4)
        tip = QLabel("叫一句她就开始听；默认「大肥鱼」和她的名字，自己的叫法用逗号隔开。")
        tip.setWordWrap(True)
        tip.setStyleSheet("color:#777;font-size:11px;")
        wv.addWidget(tip)
        row_w = QHBoxLayout()
        row_w.setSpacing(6)
        self.ed_wake = QLineEdit()
        self.ed_wake.setPlaceholderText("例如：小鱼儿，溟月宝")
        row_w.addWidget(self.ed_wake)
        btn_ws = QPushButton("保存唤醒词")
        btn_ws.setFixedWidth(104)
        btn_ws.clicked.connect(self._save_wake_words)
        row_w.addWidget(btn_ws)
        wv.addLayout(row_w)
        row_w2 = QHBoxLayout()
        row_w2.setSpacing(6)
        btn_voice = QPushButton("现在说一句（Ctrl+Alt+V）")
        btn_voice.clicked.connect(self.ctl.voice_listen)
        row_w2.addWidget(btn_voice)
        btn_mic = QPushButton("刷新麦克风")
        btn_mic.setFixedWidth(96)
        btn_mic.clicked.connect(self._refresh_voice)
        row_w2.addWidget(btn_mic)
        self.lbl_wake = QLabel("")
        self.lbl_wake.setStyleSheet("color:#888;font-size:11px;")
        row_w2.addWidget(self.lbl_wake, 1)
        wv.addLayout(row_w2)
        return self._wrap_prefs(box_wake)

    def _tab_ambient(self):

        # ④ 天气资讯：天气实况卡片 + 六类资讯
        box_amb = QGroupBox("天气资讯")
        av = QVBoxLayout(box_amb)
        av.setSpacing(4)
        row_a1 = QHBoxLayout()
        row_a1.setSpacing(8)
        self.chk_weather = QCheckBox("开机时报天气")
        self.chk_weather.toggled.connect(self._on_weather_toggle)
        row_a1.addWidget(self.chk_weather)
        row_a1.addSpacing(10)
        row_a1.addWidget(QLabel("城市"))
        self.ed_city = QLineEdit()
        self.ed_city.setPlaceholderText("例如：北京")
        self.ed_city.setFixedWidth(120)
        row_a1.addWidget(self.ed_city)
        btn_city = QPushButton("保存")
        btn_city.setFixedWidth(60)
        btn_city.clicked.connect(self._save_city)
        row_a1.addWidget(btn_city)
        btn_w = QPushButton("刷新天气")
        btn_w.setFixedWidth(84)
        btn_w.clicked.connect(lambda: self._load_weather())
        row_a1.addWidget(btn_w)
        row_a1.addStretch()
        av.addLayout(row_a1)

        # v3.0.10：天气实况卡片（温度大字 + 描述 + 体感/湿度/风/降水/空气 + 来源时间）
        card = QGroupBox("现在天气")
        cg = QVBoxLayout(card)
        cg.setSpacing(3)
        crow = QHBoxLayout()
        crow.setSpacing(12)
        self.lbl_w_temp = QLabel("--°")
        # v3.0.14：天气字看不清 → 温度加粗放大，旁边描述与明细都提一档字号/加深颜色
        # v3.0.23（第 9 条）：原来温度/描述写死 #22212a 这类深灰，深色主题下等于没字。
        # 统一从主题调色板取，浅色深色都看得清。
        pal = theme.palette(self.ctl.config.get("theme", theme.DEFAULT))
        self.lbl_w_temp.setStyleSheet(
            f"font-size:34px;font-weight:700;color:{pal['label']};")
        crow.addWidget(self.lbl_w_temp)
        self.lbl_w_desc = QLabel("还没拿到天气")
        self.lbl_w_desc.setStyleSheet(
            f"font-size:18px;font-weight:600;color:{pal['label']};")
        crow.addWidget(self.lbl_w_desc, 1)
        cg.addLayout(crow)
        self.lbl_w_detail = QLabel("体感 --　湿度 --　风 --　降水 --")
        self.lbl_w_detail.setStyleSheet(f"font-size:15px;color:{pal['label']};")
        self.lbl_w_detail.setWordWrap(True)
        cg.addWidget(self.lbl_w_detail)
        self.lbl_w_today = QLabel("今日 -- ~ --°　空气 --")
        self.lbl_w_today.setStyleSheet(f"font-size:15px;color:{pal['label']};")
        self.lbl_w_today.setWordWrap(True)
        cg.addWidget(self.lbl_w_today)
        self.lbl_w_src = QLabel("按城市自动取，三源级联（中国天气网 → wttr.in → open-meteo）")
        self.lbl_w_src.setStyleSheet(f"font-size:12px;color:{pal['hint']};")
        self.lbl_w_src.setWordWrap(True)
        cg.addWidget(self.lbl_w_src)
        av.addWidget(card)

        row_a2 = QHBoxLayout()
        row_a2.setSpacing(8)
        self.chk_news = QCheckBox("开机说条资讯")
        self.chk_news.toggled.connect(self._on_news_toggle)
        row_a2.addWidget(self.chk_news)
        row_a2.addSpacing(10)
        btn_now = QPushButton("现在试一条")
        btn_now.setFixedWidth(104)
        btn_now.clicked.connect(self._ambient_now)
        row_a2.addWidget(btn_now)
        self.lbl_amb = QLabel("")
        self.lbl_amb.setStyleSheet("color:#888;font-size:11px;")
        row_a2.addWidget(self.lbl_amb, 1)
        av.addLayout(row_a2)

        # v2.9.8 分类资讯：新闻/体育/娱乐/科技/金融/政治
        # v3.0.14：分类按钮从横排挪到资讯框左侧竖排，右侧留给正文，纵向空间全给资讯
        news_row = QHBoxLayout()
        news_row.setSpacing(8)
        cat_col = QVBoxLayout()
        cat_col.setSpacing(4)
        cat_col.setContentsMargins(0, 0, 0, 0)
        lbl_cat = QLabel("资讯分类")
        lbl_cat.setStyleSheet(f"font-size:12px;color:{pal['hint']};")
        cat_col.addWidget(lbl_cat)
        self.news_cat_btns = {}
        for key, label in ambient.NEWS_CATEGORIES:
            b = QPushButton(label)
            # v3.0.23：按钮原来 78×26、12px 字太小，放大到 92×32 / 14px
            b.setFixedHeight(32)
            b.setFixedWidth(92)
            b.setStyleSheet("font-size:14px;")
            b.clicked.connect(lambda _=False, k=key: self._load_news_cat(k))
            cat_col.addWidget(b)
            self.news_cat_btns[key] = b
        cat_col.addStretch(1)
        news_row.addLayout(cat_col, 0)
        self.txt_news = QTextEdit()
        self.txt_news.setReadOnly(True)
        # v3.0.10：不再卡 86px，直接撑到页面底部（以前只能看到 3 行，标题挤成一坨）
        self.txt_news.setMinimumHeight(120)
        # v3.0.14：正文默认字号偏小，统一提到 13px + 1.5 倍行距，看着不费劲
        self.txt_news.setStyleSheet(
            f"QTextEdit{{font-size:14px;color:{pal['label']};"
            f"background:{pal['input_bg']};line-height:170%;padding:10px;}}")
        self.txt_news.setPlaceholderText("点左边任一分类，这里列最新标题")
        news_row.addWidget(self.txt_news, 1)
        av.addLayout(news_row, 1)
        # 天气不在构造时联网：面板默认停在聊天页，构造即拉天气会留下
        # 一个正在跑的 QThread，退出时容易 0xC0000409。切到本页再拉。
        return self._wrap_prefs(box_amb, fill=True)

    def _tab_pet_behavior(self):
        """桌宠行为：碎碎念、点击音效、始终指定、大小、换装、形态、跟随鼠标。"""
        return self._wrap_prefs(self._build_pet_box())

    @staticmethod
    def _wrap_prefs(inner, fill: bool = False) -> QWidget:
        """把单个分组包成一张子标签页（顶部对齐，底部留白）。

        fill=True：让 inner 撑满整页（资讯框要顶到页面底部时用），不留底部空白。
        """
        page = QWidget()
        lay = QVBoxLayout(page)
        if fill:
            lay.setContentsMargins(4, 4, 4, 2)
        else:
            lay.setContentsMargins(4, 6, 4, 4)
        lay.addWidget(inner, 1 if fill else 0)
        if not fill:
            lay.addStretch()
        return page

    def _load_weather(self):
        """后台取天气并填卡片：优先用她刚播报过的缓存，没有就现场联网。"""
        w0 = getattr(self, "_weather_worker", None)
        if w0 is not None and w0.isRunning():
            return
        city = ""
        try:
            city = (self.ctl.config.get("weather_city", "") or "").strip() \
                or ((getattr(self.ctl, "_ambient_cache", {}) or {}).get("city") or "")
        except Exception:  # noqa: BLE001
            city = ""
        if city:
            self.ed_city.setText(city)
        cached = {}
        try:
            cached = (getattr(self.ctl, "_ambient_cache", {}) or {}).get("weather") or {}
        except Exception:  # noqa: BLE001
            cached = {}
        if cached.get("t") is not None:
            self._show_weather(cached, city, cached=True)
        if not city:
            self.lbl_w_src.setText("没填城市，填完点「刷新天气」。")
            return
        self.lbl_w_src.setText(f"正在取 {city} 的天气…")
        try:
            w = ambient.WeatherWorker(city)
        except Exception as e:  # noqa: BLE001
            self.lbl_w_src.setText(f"取天气失败：{e}")
            return
        w.done.connect(lambda data, c=city: self._show_weather(data, c))
        w.failed.connect(lambda err: self.lbl_w_src.setText(f"{city} 天气没拿到：{err}"))
        self._weather_worker = w       # 保引用，防止线程被回收
        w.start()

    def _show_weather(self, w: dict, city: str, cached: bool = False):
        """把天气字典渲染成卡片。"""
        if not w or w.get("t") is None:
            self.lbl_w_src.setText(f"{city} 天气没拿到")
            return
        try:
            t = float(w.get("t"))
            self.lbl_w_temp.setText(f"{t:.0f}°")
            desc = str(w.get("text") or "未知")
            self.lbl_w_desc.setText(f"{city} · {desc}")
            bits = []
            if w.get("feels") is not None:
                bits.append(f"体感 {float(w['feels']):.0f}°")
            if w.get("hum") is not None:
                bits.append(f"湿度 {int(float(w['hum']))}%")
            if w.get("wind") is not None:
                bits.append(f"风 {float(w['wind']):.1f} km/h")
            if w.get("pop") is not None:
                bits.append(f"降水 {int(float(w['pop']))}%")
            if w.get("air"):
                bits.append(f"空气 {w['air']}")
            self.lbl_w_detail.setText("　".join(bits) if bits else "体感/湿度/风暂无")
            if w.get("tmax") is not None or w.get("tmin") is not None:
                hi = "-" if w.get("tmax") is None else f"{float(w['tmax']):.0f}"
                lo = "-" if w.get("tmin") is None else f"{float(w['tmin']):.0f}"
                self.lbl_w_today.setText(f"今日 {lo} ~ {hi}°")
            else:
                self.lbl_w_today.setText("今日高低温暂无")
            src = {"itboy": "中国天气网", "wttr": "wttr.in", "openmeteo": "open-meteo"}.get(
                str(w.get("src") or ""), str(w.get("src") or "未知源"))
            stamp = datetime.datetime.now().strftime("%H:%M")
            self.lbl_w_src.setText(
                f"数据源：{src}　更新 {stamp}" + ("（缓存）" if cached else ""))
        except Exception as e:  # noqa: BLE001
            self.lbl_w_src.setText(f"天气显示出错：{e}")

    def _load_news_cat(self, key: str):
        """点分类按钮 → 后台抓该类头条，结果贴到小文本框。"""
        w0 = getattr(self, "_news_worker", None)
        if w0 is not None and w0.isRunning():
            self.txt_news.setPlainText("上一类还在抓，等它回来再点。")
            return
        label = dict(ambient.NEWS_CATEGORIES).get(key, key)
        self.txt_news.setPlainText(f"正在抓{label}…")
        worker = ambient.NewsWorker(key, 12)
        worker.done.connect(lambda items, lb=label: self._show_news_cat(lb, items))
        worker.failed.connect(lambda err: self.txt_news.setPlainText(f"{label}没抓成：{err}"))
        self._news_worker = worker
        worker.start()

    def _show_news_cat(self, label: str, items: list):
        if not items:
            self.txt_news.setPlainText(f"{label}：这次没抓到，过会儿再试。")
            return
        # v3.0.23（第 9 条）：条数提到 12 条、条间空行，尽量把资讯框铺满
        self.txt_news.setPlainText("\n\n".join(f"· {t}" for t in items))

    # ---------- 设置页动作 ----------
    def _on_scatter_toggle(self, v: bool):
        self.ctl.config["allow_icon_scatter"] = bool(v)
        self.ctl.save_config()

    def _on_timeline_toggle(self, v: bool):
        self.ctl.config["anim_timeline"] = bool(v)
        self.ctl.save_config()

    def _on_rig_toggle(self, v: bool):
        self.ctl.config["rig_mesh"] = bool(v)
        self.ctl.save_config()

    def _on_skel_toggle(self, v: bool):
        self.ctl.config["skeletal"] = bool(v)
        self.ctl.save_config()

    def _build_pet_box(self) -> QGroupBox:
        """v2.9.7「桌宠行为」：把散在养成页/提醒页/托盘里的零碎开关收在一处。"""
        box = QGroupBox("桌宠行为")
        pv = QVBoxLayout(box)
        pv.setSpacing(6)

        row1 = QHBoxLayout()
        row1.setSpacing(10)
        self.chk_chatter = QCheckBox("碎碎念")
        self.chk_chatter.setToolTip("没在聊天、也不在做事的时候，自己嘟囔两句")
        self.chk_chatter.toggled.connect(self.ctl.toggle_chatter)
        row1.addWidget(self.chk_chatter)
        self.chk_click_sound = QCheckBox("点击音效")
        self.chk_click_sound.setToolTip("点她（摸头）时那一声「噗叽」")
        self.chk_click_sound.toggled.connect(self._on_click_sound)
        row1.addWidget(self.chk_click_sound)
        row1.addStretch()
        pv.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setSpacing(10)
        self.chk_topmost = QCheckBox("始终置顶")
        self.chk_topmost.toggled.connect(self._on_topmost)
        row2.addWidget(self.chk_topmost)
        self.chk_follow = QCheckBox("跟随鼠标")
        self.chk_follow.toggled.connect(self._on_follow)
        row2.addWidget(self.chk_follow)
        row2.addStretch()
        pv.addLayout(row2)

        # v3.0.6：撞图标会真的挪桌面图标，移到一次图标资源管理器就刷新一次，
        # 所以收成显式开关，默认关（只做动作和气泡，不动真实图标）。
        row_icon = QHBoxLayout()
        self.chk_scatter = QCheckBox("满屏跑时撞乱桌面图标")
        self.chk_scatter.setToolTip(
            "打开后，她撞到的东西会把附近桌面图标挪开，2.6 秒后再复位；"
            "挪动/复位会让资源管理器重排一次（看起来像桌面刷新）。\n"
            "默认关闭：只撞、只喊疼，不碰真实图标。")
        self.chk_scatter.toggled.connect(self._on_scatter_toggle)
        row_icon.addWidget(self.chk_scatter)
        row_icon.addStretch()
        pv.addLayout(row_icon)

        # v3.0.11：动作走关键帧时间轴（轨道×关键帧×缓动+事件点）。
        # 关掉就退回旧的手写公式，方便对照哪个更好看。
        row_anim = QHBoxLayout()
        self.chk_timeline = QCheckBox("动作用关键帧动画引擎")
        self.chk_timeline.setToolTip(
            "开：蹦跳/摔跤/螃蟹步/左右看等 8 个代码动作改由时间轴驱动，"
            "起落带缓动、落地有压扁和脚步声。\n"
            "关：用旧的手写公式（匀速跳动）。默认开。")
        self.chk_timeline.toggled.connect(self._on_timeline_toggle)
        row_anim.addWidget(self.chk_timeline)
        self.chk_rig = QCheckBox("走路真屈膝")
        self.chk_rig.setToolTip(
            "开：走路/小跑时整张立绘按腿部骨骼扭网格，两条腿真的绕髋、绕膝转。\n"
            "关：退回旧的条带横移（整段身体倾斜，腿不弯）。默认开。")
        self.chk_rig.toggled.connect(self._on_rig_toggle)
        row_anim.addWidget(self.chk_rig)
        row_anim.addStretch()
        pv.addLayout(row_anim)

        # v3.0.13：游戏引擎式骨骼（骨架 + 蒙皮 + 动作剪辑）
        row_skel = QHBoxLayout()
        self.chk_skel = QCheckBox("骨骼引擎动画（走路/跑步）")
        self.chk_skel.setToolTip(
            "开：走路/跑步由骨架驱动（髋-膝-踝三级骨 + 顶点蒙皮 + 动作剪辑），"
            "腿有抬腿相和支撑相、鞋保持水平。\n"
            "关：退回网格腿（单段两骨）或条带横移。默认开。")
        self.chk_skel.toggled.connect(self._on_skel_toggle)
        row_skel.addWidget(self.chk_skel)
        row_skel.addStretch()
        pv.addLayout(row_skel)

        row3 = QHBoxLayout()
        row3.setSpacing(6)
        row3.addWidget(QLabel("换装"))
        self.skin_combo = QComboBox()
        for key, (label, _) in SKINS.items():
            self.skin_combo.addItem(label, key)
        self.skin_combo.currentIndexChanged.connect(
            lambda _: self.ctl.set_skin(self.skin_combo.currentData()))
        row3.addWidget(self.skin_combo, 1)
        row3.addSpacing(8)
        row3.addWidget(QLabel("大小"))
        self.size_combo = QComboBox()
        for label in SIZE_LEVELS:
            self.size_combo.addItem(label)
        self.size_combo.currentIndexChanged.connect(
            lambda _: self.ctl.set_size(self.size_combo.currentText()))
        row3.addWidget(self.size_combo)
        pv.addLayout(row3)

        row4 = QHBoxLayout()
        row4.setSpacing(6)
        row4.addWidget(QLabel("形态"))
        self.form_combo = QComboBox()
        for fk in FORM_LABELS:
            self.form_combo.addItem(FORM_LABELS[fk], fk)
        self.form_combo.currentIndexChanged.connect(
            lambda _: self.ctl.set_form(self.form_combo.currentData()))
        row4.addWidget(self.form_combo)
        row4.addSpacing(8)
        row4.addWidget(QLabel("主题"))
        self.theme_combo = QComboBox()
        for mode, label in theme.MODES:
            self.theme_combo.addItem(label, mode)
        self.theme_combo.currentIndexChanged.connect(self._on_theme_change)
        row4.addWidget(self.theme_combo)
        row4.addStretch()
        pv.addLayout(row4)
        return box

    def _on_click_sound(self, on: bool):
        self.ctl.config["click_sound_on"] = bool(on)
        self.ctl.save_config()

    def _on_topmost(self, on: bool):
        try:
            self.ctl.pet.set_topmost(bool(on))
        except Exception:  # noqa: BLE001
            pass
        self.ctl.config["topmost"] = bool(on)
        self.ctl.save_config()

    def _on_follow(self, on: bool):
        self.ctl.config["follow_mouse"] = bool(on)
        try:
            self.ctl.pet.set_follow(bool(on))
        except Exception:  # noqa: BLE001
            pass
        self.ctl.save_config()

    def _on_theme_change(self, _=None):
        mode = self.theme_combo.currentData() or theme.DEFAULT
        self.ctl.set_theme(mode)
        self.apply_theme()


    def _pick_store_dir(self):
        d = QFileDialog.getExistingDirectory(self, "选一个盘或文件夹当新的储存位置")
        if d:
            self.ed_store.setText(d)

    def _open_data_dir(self):
        p = paths.data_dir()
        QDesktopServices.openUrl(QUrl.fromLocalFile(p))

    def _migrate_store(self):
        """v3.0.22：后台复制 + 断点续传（原来 shutil.copytree 同步复制，中断就从头来）。"""
        target = self.ed_store.text().strip()
        if not target:
            self.lbl_store_msg.setText("先点「浏览…」选一个文件夹。")
            return
        src = paths.data_dir()
        if os.path.normcase(os.path.abspath(target)) == os.path.normcase(os.path.abspath(src)):
            self.lbl_store_msg.setText("这就是现在的位置，不用迁。")
            return
        th = getattr(self, "mig_thread", None)
        if th is not None and th.isRunning():
            self.lbl_store_msg.setText("上一次迁移还在跑，等它结束或先点「停止迁移」。")
            return
        try:
            os.makedirs(target, exist_ok=True)
        except OSError as e:
            self.lbl_store_msg.setText(f"迁移失败：{e}")
            return
        self._mig_src, self._mig_dst = src, target
        self.btn_migrate.setEnabled(False)
        self.btn_migrate_stop.setEnabled(True)
        self.lbl_store_msg.setText("开始复制…（可断点续传：中途停了，再点一次「迁移到这里」会接着传）")
        self.mig_thread = migrate.MigrateThread(src, target, self)
        self.mig_thread.progressed.connect(self._on_migrate_progress)
        self.mig_thread.finished_ok.connect(self._on_migrate_done)
        self.mig_thread.failed.connect(self._on_migrate_failed)
        self.mig_thread.start()

    def _on_migrate_progress(self, done: int, total: int, rel: str):
        pct = (done / total * 100) if total else 100
        self.lbl_store_msg.setText(
            f"已复制 {done / 1048576:.0f} / {total / 1048576:.0f} MB（{pct:.0f}%）｜{rel}")

    def _stop_migrate(self):
        th = getattr(self, "mig_thread", None)
        if th is not None and th.isRunning():
            th.stop()
            self.lbl_store_msg.setText("正在停…已复制的文件会保留，下次接着传。")

    def _on_migrate_failed(self, msg: str):
        self.btn_migrate.setEnabled(True)
        self.btn_migrate_stop.setEnabled(False)
        self.lbl_store_msg.setText(f"迁移失败：{msg}（已复制的部分保留，再点一次会续传）")

    def _on_migrate_done(self, stats: dict):
        src, target = self._mig_src, self._mig_dst
        self.btn_migrate.setEnabled(True)
        self.btn_migrate_stop.setEnabled(False)
        if stats.get("copied_files", 0) == 0 and stats.get("skipped_files", 0) == 0:
            self.lbl_store_msg.setText("没有可迁移的内容。")
            return
        try:
            with open(os.path.join(src, "data_root.txt"), "w", encoding="utf-8") as f:
                f.write(target)
            # v2.9.8：复制完删旧；删不掉的（被占用的库/缓存）记进 pending_cleanup.json
            import json
            import shutil
            removed, failed = 0, []
            for name in os.listdir(src):
                if name == "data_root.txt":
                    continue
                p = os.path.join(src, name)
                try:
                    shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
                    removed += 1
                except OSError:
                    failed.append(name)
            if failed:
                try:
                    with open(os.path.join(paths.default_data_dir(), "pending_cleanup.json"),
                              "w", encoding="utf-8") as f:
                        json.dump({"src": src, "names": failed}, f, ensure_ascii=False)
                except OSError:
                    pass
            mb = stats.get("copied_bytes", 0) / 1048576
            msg = (f"已复制 {stats['copied_files']} 个文件（{mb:.0f} MB）、"
                   f"续传跳过 {stats['skipped_files']} 个｜旧目录删掉 {removed} 项。重启后生效。")
            if failed:
                msg += f" 还有 {len(failed)} 项被占用（{', '.join(failed[:3])}），下次启动会自动清掉。"
            self.lbl_store_msg.setText(msg)
        except OSError as e:
            self.lbl_store_msg.setText(f"复制完成但收尾失败：{e}")

    def _reset_store(self):
        try:
            roots = [paths.default_data_dir(), paths.legacy_data_dir()]
            removed = 0
            for root in roots:
                p = os.path.join(root, "data_root.txt")
                if os.path.exists(p):
                    os.remove(p)
                    removed += 1
            if removed:
                self.lbl_store_msg.setText("已清除储存位置指针，重启后按默认位置读取。")
            else:
                self.lbl_store_msg.setText("没有找到储存位置指针，当前已经按默认位置读取。")
        except OSError as e:
            self.lbl_store_msg.setText(f"改回失败：{e}")

    def _save_wake_words(self):
        words = [x.strip() for x in self.ed_wake.text().replace("，", ",").split(",") if x.strip()]
        self.ctl.config["wake_words_extra"] = words[:6]
        self.ctl.save_config()
        self.lbl_wake.setText("已保存：" + ("、".join(words[:6]) if words else "（只保留默认叫法）"))

    def _on_weather_toggle(self, on: bool):
        self.ctl.config["weather_on"] = bool(on)
        self.ctl.save_config()

    def _on_news_toggle(self, on: bool):
        self.ctl.config["news_on"] = bool(on)
        self.ctl.save_config()

    def _save_city(self):
        city = self.ed_city.text().strip()
        if not city:
            self.lbl_amb.setText("城市没填。")
            return
        self.ctl.set_weather_city(city)
        self.lbl_amb.setText(f"已改成 {city}，正在重新拉天气。")

    def _ambient_now(self):
        try:
            self.ctl._on_ambient_tick(force=True)
            self.lbl_amb.setText("已经在拉了，等几秒她就开口。")
        except Exception as e:  # noqa: BLE001
            self.lbl_amb.setText(f"拉取失败：{e}")

    def _goto_chat(self):
        """与新设置页「聊天」合并后的唯一切换入口：直接跳到左侧聊天页并聚焦输入框。"""
        try:
            for row in range(self.side.count()):
                if self.side.item(row).text() == "聊天":
                    self.side.setCurrentRow(row)
                    break
        except Exception:  # noqa: BLE001
            pass
        try:
            self.chat_input.setFocus()
        except Exception:  # noqa: BLE001
            pass

    # ---------- 设置页 ----------
    def _scrollable(self, page: QWidget):
        """把一页塞进竖向滚动区：内容比窗口高时滚动，而不是把控件压扁。"""
        from PySide6.QtWidgets import QFrame
        sc = QScrollArea()
        sc.setObjectName("PageScroll")
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.NoFrame)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sc.setWidget(page)
        # 页面里没写颜色的控件走调色板，别用系统默认（浅色系统上会变成深字压深底）
        pal = theme.palette(self.ctl.config.get("theme", theme.DEFAULT))
        sc.setStyleSheet(
            "QScrollArea{background:transparent;border:none;}"
            "QScrollArea > QWidget > QWidget{background:transparent;}"
            f"QLabel, QCheckBox, QRadioButton, QGroupBox{{color:{pal['label']};}}")
        return sc

    def _tab_settings(self):
        w = QWidget()
        root = QVBoxLayout(w)

        # v3.0.15：原来的「联网后端管理」表单换成照参考图做的「模型 API 接入」卡片
        self.api_card = ApiAccessCard(self.ctl)
        root.addWidget(self.api_card)

        # 自主行动
        box_auto = QGroupBox("自主行动")
        ra = QVBoxLayout(box_auto)
        self.chk_auto = QCheckBox("允许她自己闲逛、说话、跑动（无操作时触发）")
        self.chk_auto.toggled.connect(self.ctl.set_auto)
        ra.addWidget(self.chk_auto)
        root.addWidget(box_auto)

        root.addWidget(self._build_llm_box())
        root.addWidget(self._build_cloud_box())

        root.addStretch()
        return w

    def _build_cloud_box(self) -> QGroupBox:
        """云端模型能拿到哪些本地数据：知识库摘录默认关闭。"""
        box = QGroupBox("云端模型与本地数据")
        cv = QVBoxLayout(box)
        self.chk_kb_cloud = QCheckBox("允许知识库摘录发给云端模型（默认关）")
        self.chk_kb_cloud.setChecked(bool(self.ctl.config.get("kb_cloud", False)))
        self.chk_kb_cloud.setToolTip(
            "关：云端聊天不读取本地知识库，只有本地模型能用。\n"
            "开：每轮最多 2 段、700 字的本地知识库摘录会进入云端模型的 system prompt。\n"
            "个人文档、合同、病历等建议保持关闭。")
        self.chk_kb_cloud.toggled.connect(self._on_kb_cloud_toggle)
        cv.addWidget(self.chk_kb_cloud)
        note = QLabel("关闭时本地知识库仍可被本地模型使用；开启后云端模型也能引用。")
        note.setWordWrap(True)
        note.setStyleSheet("color:#888;font-size:11px;")
        cv.addWidget(note)
        return box

    def _build_llm_box(self) -> QGroupBox:
        """「本地大模型」分组：v2.9.6 起从「语音人格」页挪到「自定义模型」页。"""
        box_llm = QGroupBox("本地大模型（离线推理，云端不可用时兜底）")
        lv = QVBoxLayout(box_llm)
        self.lbl_llm = QLabel("")
        self.lbl_llm.setWordWrap(True)
        lv.addWidget(self.lbl_llm)
        row_l = QHBoxLayout()
        btn_start = QPushButton("启动本地模型")
        btn_start.clicked.connect(self._start_llm)
        row_l.addWidget(btn_start)
        btn_stop = QPushButton("停止")
        btn_stop.clicked.connect(self._stop_llm)
        row_l.addWidget(btn_stop)
        btn_ref = QPushButton("刷新状态")
        btn_ref.clicked.connect(self._refresh_llm)
        row_l.addWidget(btn_ref)
        lv.addLayout(row_l)
        self.chk_llm = QCheckBox("优先用本地模型回答（不勾 = 配了 API 就先用 API）")
        self.chk_llm.setChecked(bool(self.ctl.config.get("llm_prefer_local", False)))
        self.chk_llm.setToolTip(
            "勾选：本地模型可用时先走本地；未勾选：只要 API 有 key 就先走 API，"
            "本地模型仅在没有 API 时兜底。取消勾选不会关闭本地模型。")
        self.chk_llm.toggled.connect(self._on_llm_toggle)
        lv.addWidget(self.chk_llm)

        # v3.0.4 省内存：本地 4B 模型常驻约 2.3GB，空闲久了自动卸载
        row_unload = QHBoxLayout()
        row_unload.addWidget(QLabel("空闲自动卸载："))
        self.spin_unload = QSpinBox()
        self.spin_unload.setRange(0, 240)
        self.spin_unload.setSuffix(" 分钟")
        self.spin_unload.setSpecialValueText("从不卸载")
        self.spin_unload.setValue(int(self.ctl.config.get("llm_idle_unload_min", 20) or 0))
        self.spin_unload.setToolTip(
            "本地模型加载后常驻内存约 2.3GB（4B/4bit）。闲置超过这个时长就自动停掉，\n"
            "把内存还给系统；下次聊天会自动重新加载（约 8–15 秒）。设 0 表示一直挂着。")
        self.spin_unload.valueChanged.connect(self._on_unload_changed)
        row_unload.addWidget(self.spin_unload)
        lbl_unload = QLabel("（闲着就卸，省 2.3GB；选了就下次聊天再唤醒）")
        lbl_unload.setStyleSheet("color:#888;font-size:11px;")
        row_unload.addWidget(lbl_unload, 1)
        lv.addLayout(row_unload)

        # v2.9.7 硬件适配：按本机显存/内存选最搭的模型
        self.lbl_hw = QLabel("")
        self.lbl_hw.setWordWrap(True)
        self.lbl_hw.setStyleSheet("color:#888;font-size:11px;")
        lv.addWidget(self.lbl_hw)
        row_hw = QHBoxLayout()
        btn_hw = QPushButton("按本机配置重新推荐")
        btn_hw.clicked.connect(self._recheck_hardware)
        row_hw.addWidget(btn_hw)
        row_hw.addStretch()
        lv.addLayout(row_hw)
        self._refresh_hw_label()

        # v2.9.8：模型仓库与建议直接建在这里（之前这组只有状态和推荐文字，看不到有哪些能下）
        lv.addWidget(QLabel("模型仓库（一键下载，走 hf-mirror 镜像；★ = 本机推荐）"))
        self.lst_repo = QListWidget()
        # v3.0.3：原来只给最大高度 112，布局又把它压到一行高，等于仓库藏起来了。
        # 改成给最小高度，让用户一眼能看到 ★ 推荐那几行，其余滚一下也能选。
        self.lst_repo.setMinimumHeight(168)
        self.lst_repo.setMaximumHeight(220)
        self.lst_repo.itemDoubleClicked.connect(lambda _: self._dl_repo_item())
        lv.addWidget(self.lst_repo)
        row_repo = QHBoxLayout()
        btn_dl = QPushButton("下载选中的")
        btn_dl.clicked.connect(self._dl_repo_item)
        row_repo.addWidget(btn_dl)
        btn_repo = QPushButton("刷新仓库")
        btn_repo.clicked.connect(self._refresh_repo_list)
        row_repo.addWidget(btn_repo)
        row_repo.addStretch()
        lv.addLayout(row_repo)
        self.lbl_repo_msg = QLabel("")
        self.lbl_repo_msg.setWordWrap(True)
        self.lbl_repo_msg.setStyleSheet("color:#888;font-size:11px;")
        lv.addWidget(self.lbl_repo_msg)
        self._refresh_repo_list()
        return box_llm

    def _refresh_repo_list(self):
        """列出内置模型仓库：推荐标记、体积、已装/可下状态。"""
        try:
            installed = {m["name"] for m in self.ctl.local_models()}
        except Exception:  # noqa: BLE001
            installed = set()
        rec_id, rec_name = "", ""
        try:
            import hardware
            item, _why = hardware.best()
            if item:
                rec_id, rec_name = item["id"], item["name"]
        except Exception:  # noqa: BLE001
            pass
        self.lst_repo.clear()
        for it in models_catalog.CATALOG:
            star = "★ " if it["id"] == rec_id else "　 "
            if it["file"] in installed:
                state = "已装"
            elif models_catalog.can_download(it):
                state = "可下"
            else:
                state = "仅仓库"
            row = QListWidgetItem(
                f"{star}{it['name']}｜{models_catalog.fmt_size(it['size_mb'])}｜{state}")
            row.setData(Qt.UserRole, it["id"])
            row.setToolTip(it.get("note", ""))
            self.lst_repo.addItem(row)
        if rec_name:
            self.lbl_repo_msg.setText(f"★ {rec_name} 是按本机配置挑的；双击一行也能下载。")

    def _dl_repo_item(self):
        it = self.lst_repo.currentItem()
        if it is None:
            self.lbl_repo_msg.setText("先选一行。")
            return
        item_id = it.data(Qt.UserRole)
        info = models_catalog.by_id(item_id) or {}
        ok = self.ctl.download_model(item_id)
        self.lbl_repo_msg.setText(
            f"开始下载 {info.get('name', item_id)}（{models_catalog.fmt_size(info.get('size_mb', 0))}）…"
            if ok else "下载没起来：检查网络，或到「自定义模型 → 本地大模型」看状态。")

    def _refresh_hw_label(self):
        try:
            import hardware
            fp = hardware.fingerprint()
            item, why = hardware.best()
            self.lbl_hw.setText(
                f"本机：{hardware.describe(fp)}\n"
                f"推荐：{item['name'] if item else '无'}（{why}）")
        except Exception:  # noqa: BLE001
            self.lbl_hw.setText("")

    def _recheck_hardware(self):
        try:
            self.ctl._check_hardware(quiet=False)
            self._refresh_hw_label()
        except Exception as e:  # noqa: BLE001
            self.lbl_hw.setText(f"检测失败：{e}")

    def _build_audio_box(self) -> QGroupBox:
        """「音频设置（本地导入）」分组：v2.9.6 起挪到「音频库」页，属性名保持不变。"""
        box_audio = QGroupBox("音频设置（本地导入）")
        aa = QVBoxLayout(box_audio)
        self.chk_audio = QCheckBox("启用音频")
        self.chk_audio.toggled.connect(self.ctl.toggle_sound)
        aa.addWidget(self.chk_audio)

        vol_row = QHBoxLayout()
        vol_row.addWidget(QLabel("音量"))
        self.sl_volume = QSlider(Qt.Horizontal)
        self.sl_volume.setRange(0, 100)
        self.sl_volume.valueChanged.connect(self._on_volume)
        vol_row.addWidget(self.sl_volume)
        self.lbl_volume = QLabel("80")
        vol_row.addWidget(self.lbl_volume)
        aa.addLayout(vol_row)

        self.chk_follow_sys = QCheckBox("音量跟随系统（系统调小时桌宠一起变小）")
        self.chk_follow_sys.toggled.connect(self.ctl.audio.set_follow_system)
        aa.addWidget(self.chk_follow_sys)

        act_row = QHBoxLayout()
        self.cb_audio_action = QComboBox()
        for key, label in AUDIO_ACTIONS:
            self.cb_audio_action.addItem(label, key)
        act_row.addWidget(self.cb_audio_action)
        btn_import = QPushButton("导入音频…")
        btn_import.clicked.connect(self._import_audio)
        btn_clear = QPushButton("清除")
        btn_clear.clicked.connect(self._clear_audio)
        act_row.addWidget(btn_import)
        act_row.addWidget(btn_clear)
        aa.addLayout(act_row)
        self.lbl_audio_file = QLabel("未绑定音频文件")
        self.lbl_audio_file.setStyleSheet("color:#888;font-size:11px;")
        aa.addWidget(self.lbl_audio_file)
        return box_audio

    def _build_update_box(self) -> QGroupBox:
        """「帮助与维护」分组：检查更新 + 清单地址 + 诊断日志 + 软件信息。"""
        box_upd = QGroupBox("帮助与维护")
        u = QVBoxLayout(box_upd)
        u.setSpacing(4)
        row_upd = QHBoxLayout()
        btn_upd = QPushButton("检查更新")
        btn_upd.clicked.connect(self._check_update)
        row_upd.addWidget(btn_upd)
        self.lbl_update = QLabel("")
        self.lbl_update.setStyleSheet("color:#8a8a8a;font-size:11px;")
        row_upd.addWidget(self.lbl_update, 1)
        u.addLayout(row_upd)

        row_url = QHBoxLayout()
        row_url.addWidget(QLabel("清单"))
        self.ed_update_url = QLineEdit()
        self.ed_update_url.setPlaceholderText("可选：更新清单 JSON 地址，留空只能手动装新版")
        row_url.addWidget(self.ed_update_url, 1)
        u.addLayout(row_url)

        row_log = QHBoxLayout()
        btn_log = QPushButton("看诊断日志")
        btn_log.clicked.connect(self._open_log)
        row_log.addWidget(btn_log)
        btn_dir = QPushButton("打开数据目录")
        btn_dir.clicked.connect(self._open_data_dir)
        row_log.addWidget(btn_dir)
        row_log.addStretch()
        u.addLayout(row_log)

        import sys as _sys
        prog_dir = (os.path.dirname(os.path.abspath(_sys.executable))
                    if getattr(_sys, "frozen", False)
                    else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        info = (f"程序目录：{prog_dir}\n"
                f"数据目录：{paths.data_dir()}\n"
                f"本地引擎：{paths.runtime_dir()}\\dafeiyu\\dafeiyu-server.exe")
        lbl_info = QLabel(info)
        lbl_info.setWordWrap(True)
        lbl_info.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lbl_info.setStyleSheet("color:#888;font-size:10px;")
        u.addWidget(lbl_info)
        return box_upd

    # ---------- 后端交互（v3.0.15：表单已并入 ApiAccessCard，旧入口保留为转发） ----------
    def _on_profile_switch(self, idx: int):
        if idx >= 0 and getattr(self, "api_card", None):
            self.api_card._use(idx)

    def _new_profile(self):
        if getattr(self, "api_card", None):
            self.api_card._new_profile()

    def _delete_profile(self):
        if getattr(self, "api_card", None):
            self.api_card._disconnect(self.api_card._idx)

    def _reload_profiles(self):
        if getattr(self, "api_card", None):
            self.api_card.refresh()

    def _fill_profile_fields(self):
        if getattr(self, "api_card", None):
            self.api_card.refresh()

    # ---------- 音频交互 ----------
    def _on_volume(self, v: int):
        self.lbl_volume.setText(str(v))
        self.ctl.audio.set_volume(v)

    def _current_action(self) -> str:
        return self.cb_audio_action.currentData()

    def _import_audio(self):
        action = self._current_action()
        path, _ = QFileDialog.getOpenFileName(
            self, "选择音频文件", "", "音频文件 (*.mp3 *.wav *.ogg *.m4a *.flac *.aac *.wma)")
        if path:
            saved = self.ctl.audio.import_action(action, path)
            if saved:
                self.lbl_audio_file.setText(saved)
                self.ctl.save_config()
            else:
                self.lbl_audio_file.setText("导入失败，格式不支持或文件被占用。")

    def _clear_audio(self):
        action = self._current_action()
        self.ctl.audio.clear_action(action)
        self.ctl.save_config()
        self.lbl_audio_file.setText("未绑定音频文件")

    def _refresh_audio_label(self):
        action = self._current_action()
        path = self.ctl.audio.action_path(action)
        self.lbl_audio_file.setText(path if path else "未绑定音频文件")

    # ---------- 记忆本地保存（v2.4） ----------
    def _backup_memory(self):
        """把 memory.db / knowledge.db / config.json 复制到用户选的文件夹。"""
        import shutil
        import time

        dst_dir = QFileDialog.getExistingDirectory(self, "选择备份文件夹")
        if not dst_dir:
            return
        stamp = time.strftime("%Y%m%d-%H%M%S")
        target = os.path.join(dst_dir, f"WhaleGirlPet-记忆备份-{stamp}")
        try:
            os.makedirs(target, exist_ok=True)
            copied = []
            for name in ("memory.db", "knowledge.db", "config.json"):
                src = os.path.join(paths.account_dir(), name)
                if os.path.exists(src):
                    shutil.copyfile(src, os.path.join(target, name))
                    copied.append(name)
            self.lbl_mem.setText(f"已备份到 {target}（{len(copied)} 个文件）")
        except OSError as e:
            self.lbl_mem.setText(f"备份失败：{e}")

    def _export_memory_readable(self):
        """导出一份人能直接读的清单（TXT）。"""
        import time

        p, _ = QFileDialog.getSaveFileName(
            self, "导出记忆清单", f"记忆清单-{time.strftime('%Y%m%d')}.txt", "文本 (*.txt)")
        if not p:
            return
        try:
            lines = [f"鲸鱼娘桌宠 · 记忆与知识导出", time.strftime("%Y-%m-%d %H:%M:%S"), ""]
            lines.append(f"记住的对话条数：{self.ctl.memory_count()}")
            lines.append("")
            lines.append("【关于你的事实】")
            for f in self.ctl.memory_facts():
                lines.append(f"- {f['key']}：{f['value']}")
            lines.append("")
            lines.append("【知识库文档】")
            for d in self.ctl.kb_docs():
                lines.append(f"- {d['name']}（{d['chars']} 字）")
            lines.append("")
            lines.append(f"数据目录：{paths.account_dir()}")
            with open(p, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
            self.lbl_mem.setText(f"已导出到 {p}")
        except OSError as e:
            self.lbl_mem.setText(f"导出失败：{e}")

    # ---------- 音频库（v2.4） ----------
    def _refresh_hw(self):
        """读显卡/内存/线程，按显存给一句话推荐（只读，不动驱动）。"""
        try:
            import hwinfo
        except Exception:  # noqa: BLE001
            return
        h = hwinfo.snapshot()
        item, why = hwinfo.recommend(models_catalog.CATALOG)
        rec = f"推荐：{item['name']}（{item['size_mb'] / 1024:.1f}GB，{item['note']}）" if item else "推荐：无"
        self.lbl_hw.setText(f"你的配置：{hwinfo.summary()}\n{rec}｜理由：{why}")
        try:
            import gpu_guard
            backend = self.ctl.llm.backend
            tag = "Ollama / GPU" if backend == "ollama" else "dafeiyu / CPU"
            on = self.ctl.config.get("gpu_when_idle", True)
            self.lbl_gpu.setText(
                f"空闲算力调度：{'开' if on else '关'}｜{gpu_guard.summary()}｜当前引擎 {tag}")
        except Exception:  # noqa: BLE001
            self.lbl_gpu.setText("空闲算力调度：读取失败")

    def _audio_rows(self):
        """(路径, 文件名, 类别, 绑定动作) 列表：动作音效 + TTS 语音缓存。"""
        maps = self.ctl.config.get("audio", {}).get("mappings", {})
        rev = {str(v).lower(): k for k, v in maps.items()}
        rows = []
        for folder, kind in ((paths.voice_dir(), "音效"),):
            if not os.path.isdir(folder):
                continue
            for n in sorted(os.listdir(folder)):
                p = os.path.join(folder, n)
                if os.path.isfile(p) and n.lower().endswith(panel_v2.AUDIO_EXTS):
                    key = rev.get(p.lower(), "")
                    label = paths.AUDIO_ACTION_LABELS.get(key, "")
                    if not label and n.startswith("sfx_"):
                        # 人格专属：sfx_<动作>_<人格>.mp3，动作部分从文件名反推
                        body = n[4:].rsplit(".", 1)[0]
                        cand = [k for k in paths.AUDIO_ACTION_LABELS if body.startswith(k + "_")]
                        if cand:
                            k2 = max(cand, key=len)
                            pk = body[len(k2) + 1:]
                            pname = pers.get(pk)["name"] if pk else ""
                            label = paths.AUDIO_ACTION_LABELS[k2] + f"（{pname}）"
                    rows.append((p, n, kind, label or "—"))
        cache = os.path.join(paths.account_dir(), "tts_cache")
        if os.path.isdir(cache):
            names = sorted(os.listdir(cache))
            for n in names[:300]:
                p = os.path.join(cache, n)
                if os.path.isfile(p) and n.lower().endswith(panel_v2.AUDIO_EXTS):
                    rows.append((p, n, "语音缓存", "—"))
        return rows

    def _refresh_audio_lib(self):
        rows = self._audio_rows()
        tbl = self.tbl_audio
        tbl.setRowCount(len(rows))
        for i, (p, n, kind, label) in enumerate(rows):
            item = QTableWidgetItem(n)
            item.setData(Qt.UserRole, p)
            tbl.setItem(i, 0, item)
            tbl.setItem(i, 1, QTableWidgetItem(kind))
            tbl.setItem(i, 2, QTableWidgetItem(label))
            try:
                kb = max(1, os.path.getsize(p) // 1024)
                tbl.setItem(i, 3, QTableWidgetItem(f"{kb} KB"))
            except OSError:
                tbl.setItem(i, 3, QTableWidgetItem("?"))
        bindings = len(self.ctl.config.get("audio", {}).get("mappings", {}))
        pk = str(self.ctl.config.get("persona", "sichuan_sweet"))
        pname = pers.get(pk)["name"]
        own = sum(1 for r in rows if r[1].endswith(f"_{pk}.mp3"))
        self.lbl_audio_lib.setText(
            f"共 {len(rows)} 个文件（音效 {sum(1 for r in rows if r[2] == '音效')} / "
            f"语音缓存 {sum(1 for r in rows if r[2] == '语音缓存')}）；已绑定 {bindings} 个动作。\n"
            f"当前语音人格「{pname}」专属音效 {own} 条，播放动作时优先用它，没有才回退通用音效。\n"
            f"目录：{paths.voice_dir()}")

    def _selected_audio_path(self) -> str:
        row = self.tbl_audio.currentRow()
        if row < 0:
            return ""
        item = self.tbl_audio.item(row, 0)
        return str(item.data(Qt.UserRole) or "") if item else ""

    def _play_selected_audio(self):
        p = self._selected_audio_path()
        if p:
            self.ctl.audio.play_file(p)

    def _bind_selected_audio(self):
        p = self._selected_audio_path()
        if not p:
            return
        action = self.cmb_lib_action.currentData()
        self.ctl.config.setdefault("audio", {}).setdefault("mappings", {})[action] = p
        self.ctl.save_config()
        self._refresh_audio_lib()
        self._refresh_audio_label()

    def _del_selected_audio(self):
        p = self._selected_audio_path()
        if not p:
            return
        maps = self.ctl.config.get("audio", {}).get("mappings", {})
        for k in [k for k, v in maps.items() if str(v).lower() == p.lower()]:
            maps.pop(k, None)
        try:
            os.remove(p)
        except OSError:
            pass
        self.ctl.save_config()
        self._refresh_audio_lib()

    def _open_voice_dir(self):
        try:
            os.startfile(paths.voice_dir())
        except Exception:  # noqa: BLE001
            pass

    def _import_audio_to_lib(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "选择音频文件", "", "音频文件 (*.mp3 *.wav *.ogg *.m4a *.flac *.aac *.wma)")
        if not path:
            return
        action = self.cmb_lib_action.currentData()
        saved = self.ctl.audio.import_action(action, path)
        if saved:
            self.ctl.save_config()
            self._refresh_audio_lib()
        else:
            self.lbl_audio_lib.setText("导入失败：格式不支持或文件被占用。")

    # ---------- 刷新 ----------
    def refresh(self):
        st = self.ctl.state
        if not getattr(self, "_name_editing", False):
            name_now = self.ctl.get_name()
            self.lbl_name.setText(name_now)
            self.ed_name.blockSignals(True)
            self.ed_name.setText(name_now)
            self.ed_name.blockSignals(False)

        self.lbl_level.setText(f"Lv.{st.level}　经验 {st.exp}/{st.exp_need()}")
        self.lbl_coins.setText(f"金币：{st.coins}")
        _tw = {"tsundere": "傲娇", "clingy": "黏人", "sarcasm": "小毒舌",
               "gentle": "温柔", "balanced": "均衡"}
        try:
            self.lbl_trait.setText(
                f"性格：{_tw.get(self.ctl.emotion.trait_word(), '均衡')}"
                f"（只从你们的聊天里慢慢长出来，不能手动改）")
        except Exception:  # noqa: BLE001
            self.lbl_trait.setText("")
        self._set_bar(self.bar_hunger, "饱食度", st.hunger)
        self._set_bar(self.bar_thirst, "水分", st.thirst)
        self._set_bar(self.bar_mood, "心情", st.mood)
        self._set_bar(self.bar_intimacy, f"亲密度（{st.bond_label()}）", st.intimacy)
        skin = self.ctl.config.get("skin", "default")
        idx = self.skin_combo.findData(skin)
        if idx >= 0 and self.skin_combo.currentIndex() != idx:
            self.skin_combo.blockSignals(True)
            self.skin_combo.setCurrentIndex(idx)
            self.skin_combo.blockSignals(False)
        size_label = self.ctl.config.get("size_label", "中")
        idx2 = self.size_combo.findText(size_label)
        if idx2 >= 0 and self.size_combo.currentIndex() != idx2:
            self.size_combo.blockSignals(True)
            self.size_combo.setCurrentIndex(idx2)
            self.size_combo.blockSignals(False)

        # v2.9.7 桌宠行为模块
        for chk, key, default in ((self.chk_click_sound, "click_sound_on", True),
                                  (self.chk_topmost, "topmost", True),
                                  (self.chk_scatter, "allow_icon_scatter", False),
                                  (self.chk_timeline, "anim_timeline", True),
                                  (self.chk_rig, "rig_mesh", True),
                                  (self.chk_skel, "skeletal", True),
                                  (self.chk_follow, "follow_mouse", False)):
            chk.blockSignals(True)
            chk.setChecked(bool(self.ctl.config.get(key, default)))
            chk.blockSignals(False)
        form = self.ctl.config.get("form", "mature")
        fi = self.form_combo.findData(form)
        if fi >= 0 and self.form_combo.currentIndex() != fi:
            self.form_combo.blockSignals(True)
            self.form_combo.setCurrentIndex(fi)
            self.form_combo.blockSignals(False)
        ti = self.theme_combo.findData(self.ctl.config.get("theme", theme.DEFAULT))
        if ti >= 0 and self.theme_combo.currentIndex() != ti:
            self.theme_combo.blockSignals(True)
            self.theme_combo.setCurrentIndex(ti)
            self.theme_combo.blockSignals(False)

        self.chk_water.setChecked(self.ctl.config.get("water_on", True))
        self.chk_sedentary.setChecked(self.ctl.config.get("sedentary_on", True))
        self.chk_sound.setChecked(self.ctl.config.get("sound_on", True))
        self.chk_chatter.setChecked(self.ctl.config.get("chatter_on", True))
        self.chk_auto.setChecked(self.ctl.config.get("auto_on", True))
        self.ed_update_url.blockSignals(True)
        self.ed_update_url.setText(self.ctl.config.get("update_url", ""))
        self.ed_update_url.blockSignals(False)

        # v2.9.6 新「设置」页
        self.lbl_store.setText(f"数据目录：{paths.data_dir()}")
        for chk, key in ((self.chk_weather, "weather_on"), (self.chk_news, "news_on")):
            chk.blockSignals(True)
            chk.setChecked(bool(self.ctl.config.get(key, True)))
            chk.blockSignals(False)
        if not self.ed_city.hasFocus():
            self.ed_city.setText(self.ctl.config.get("weather_city", "北京"))
        if not self.ed_wake.hasFocus():
            self.ed_wake.setText("，".join(self.ctl.config.get("wake_words_extra", []) or []))
        _name = self.ctl.get_name()
        _wake = "大肥鱼" + ("" if _name == "大肥鱼" else "、" + _name)
        self.lbl_wake.setText(f"现在的叫法：{_wake}（可再加自己的）")

        # 后端
        self._reload_profiles()

        # 音频
        audio = self.ctl.config.get("audio", {})
        self.chk_audio.setChecked(audio.get("on", True))
        self.sl_volume.blockSignals(True)
        self.sl_volume.setValue(int(audio.get("volume", 80)))
        self.sl_volume.blockSignals(False)
        self.lbl_volume.setText(str(audio.get("volume", 80)))
        self.chk_follow_sys.blockSignals(True)
        self.chk_follow_sys.setChecked(bool(audio.get("follow_system", True)))
        self.chk_follow_sys.blockSignals(False)
        self._refresh_audio_label()
        if getattr(self, "tbl_audio", None) is not None:   # 音频库页已不挂载
            try:
                self._refresh_audio_lib()
            except Exception:  # noqa: BLE001
                pass

        self.refresh_tasks()
        self._refresh_v2()

    def _set_bar(self, label, name, v):
        v = max(0, min(100, v))
        # v2.9.3：原先写死 #333 + █░ 字符，深色主题下糊成一片；
        # 改成按主题取色的富文本色块条，浅/深两套主题都清楚
        pal = theme.palette(self.ctl.config.get("theme", theme.DEFAULT))
        fill = pal["bar_fill"] if v > 30 else "#e06c6c"
        num_color = pal["label"] if v > 30 else "#e06c6c"
        cells = 20
        k = int(round(v / (100 / cells)))
        bars = "".join(
            f'<span style="background:{fill if i < k else pal["bar_track"]};'
            f'color:{fill if i < k else pal["bar_track"]};">&nbsp;&nbsp;</span>'
            for i in range(cells))
        label.setText(
            f'<span style="color:{pal["label"]};font-size:12px;">{name}</span>'
            f'&nbsp;&nbsp;{bars}'
            f'&nbsp;&nbsp;<span style="color:{num_color};font-size:12px;">{v:0.0f}</span>')
        label.setStyleSheet("font-family:'Microsoft YaHei';")

    def _avatar_url(self) -> str:
        p = paths.asset_path(os.path.join("ui", "avatar.png")).replace("\\", "/")
        return "file:///" + p

    def _bubble_row(self, role: str, text: str, attachment: str, who: str, now: str):
        """一条 QQ 风格气泡行：头像 / 气泡 / 名字时间。"""
        from PySide6.QtGui import QPixmap
        from PySide6.QtWidgets import QFrame

        row = QWidget()
        h = QHBoxLayout(row)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)

        # v3.0.0：气泡宽度上限按可用宽度算；直接给 QLabel 设最大宽度，
        # 让换行由 QLabel 自己完成，不再依赖「构造时的 viewport 宽度」。
        vw = self.chat_scroll.viewport().width() or 0
        if vw <= 0:
            vw = max(360, self.width() - 190)
        maxw = max(220, int(vw * 0.72))
        text_max = max(140, maxw - 30)

        bubble = QFrame()
        bubble.setObjectName("BubbleMe" if role == "user" else "BubblePet")
        bg = "#3f6cf6" if role == "user" else "#e9eef8"
        fg = "#ffffff" if role == "user" else "#1b2434"
        radius = ("border-top-left-radius:10px;border-top-right-radius:10px;"
                  "border-bottom-left-radius:10px;border-bottom-right-radius:2px;"
                  if role == "user" else
                  "border-top-left-radius:10px;border-top-right-radius:10px;"
                  "border-bottom-left-radius:2px;border-bottom-right-radius:10px;")
        bubble.setStyleSheet(f"QFrame{{background:{bg};border:none;{radius}}}")
        bv = QVBoxLayout(bubble)
        bv.setContentsMargins(12, 9, 12, 9)
        bv.setSpacing(5)
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setMaximumWidth(text_max)
        lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lbl.setStyleSheet(f"color:{fg};font-size:13px;background:transparent;")
        # 换行后行高必须自己算：QLabel 在布局里默认只按单行算高度，多行会压住下一行气泡
        try:
            need_h = lbl.heightForWidth(text_max)
            if need_h > 0:
                lbl.setMinimumHeight(need_h)
        except Exception:  # noqa: BLE001
            pass
        bv.addWidget(lbl)

        if attachment and os.path.exists(attachment):
            name = os.path.basename(attachment)
            if attachment.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp")):
                pic = QLabel()
                pm = QPixmap(attachment)
                if not pm.isNull():
                    pic.setPixmap(pm.scaled(170, 170, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                pic.setStyleSheet("background:transparent;")
                bv.addWidget(pic)
                tip = QLabel(name)
                tip.setStyleSheet(f"color:{'#dfe6ff' if role == 'user' else '#5a667c'};font-size:10px;background:transparent;")
                bv.addWidget(tip)
            else:
                f = QLabel(f"📎 {name}  {self._fmt_size(attachment)}")
                f.setStyleSheet(f"color:{'#e8efff' if role == 'user' else '#2b6ea8'};font-size:12px;background:transparent;")
                bv.addWidget(f)

        # 宽度交给 QLabel 换行决定；这里只兜住上限，不再强制最小宽度（短句不该被拉宽）
        bubble.setMaximumWidth(maxw)

        col = QVBoxLayout()
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(3)
        col.addWidget(bubble, 0, Qt.AlignRight if role == "user" else Qt.AlignLeft)
        meta = QLabel(f"{who}   {now}")
        meta.setStyleSheet("color:#7c869c;font-size:10px;background:transparent;")
        col.addWidget(meta, 0, Qt.AlignRight if role == "user" else Qt.AlignLeft)

        if role == "user":
            h.addStretch(1)
            h.addLayout(col, 0)
        else:
            av = QLabel()
            pm = QPixmap(paths.asset_path(os.path.join("ui", "avatar.png")))
            if not pm.isNull():
                av.setPixmap(pm.scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            av.setFixedSize(32, 32)
            av.setStyleSheet("background:transparent;")
            h.addWidget(av, 0, Qt.AlignTop)
            h.addLayout(col, 0)
            h.addStretch(1)
        return row

    def append_chat(self, role: str, text: str, attachment: str = ""):
        import datetime
        import json

        entry = {"t": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                 "role": role, "text": text, "attach": attachment}
        self._chat_log.append(entry)
        try:
            if not getattr(self, "_loading", False):
                with open(self._chat_file(), "a", encoding="utf-8") as f:
                    f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError:
            pass

        # 面板没开着时不创建气泡控件：一晚上自主闲聊会堆几十个 QLabel，
        # 等下次打开面板再一次性补，既省 UI 线程也省内存。
        if not self.isVisible():
            self._pending_chat.append(entry)
            if len(self._pending_chat) > 120:
                self._pending_chat.pop(0)
            return

        self._insert_bubble(entry)
        QTimer.singleShot(0, self._scroll_chat_bottom)
        # 气泡布局要等一轮事件循环才拿到最终高度；0ms 那次经常滚不到底。
        QTimer.singleShot(150, self._scroll_chat_bottom)
        QTimer.singleShot(500, self._scroll_chat_bottom)

    def _insert_bubble(self, entry: dict):
        import datetime

        who = "我" if entry.get("role") == "user" else self.ctl.get_name()
        t = str(entry.get("t") or "")
        now = t[-5:] if len(t) >= 5 else datetime.datetime.now().strftime("%H:%M")
        row = self._bubble_row(entry.get("role", "pet"), entry.get("text", ""),
                               entry.get("attach", "") or "", who, now)
        self.chat_lay.insertWidget(self.chat_lay.count() - 1, row)

    def _flush_pending_chat(self):
        rows = self._pending_chat
        self._pending_chat = []
        for entry in rows:
            self._insert_bubble(entry)
        if rows:
            QTimer.singleShot(0, self._scroll_chat_bottom)

    def _scroll_chat_bottom(self):
        # 最小化/恢复后布局还没激活时，maximum() 仍是旧值，先强制算一遍。
        try:
            self.chat_lay.activate()
            self.chat_box.adjustSize()
        except Exception:  # noqa: BLE001
            pass
        bar = self.chat_scroll.verticalScrollBar()
        bar.setValue(bar.maximum())
        # 最小化/恢复时 maximum 可能还没算完；直接把这个气泡滚进视口。
        if self.chat_lay.count() > 1:
            item = self.chat_lay.itemAt(self.chat_lay.count() - 2)
            wdt = item.widget() if item is not None else None
            if wdt is not None:
                self.chat_scroll.ensureWidgetVisible(wdt, 0, 8)

    def _chat_file(self) -> str:
        return os.path.join(paths.account_dir(""), "chat_log.jsonl")

    @staticmethod
    def _fmt_size(path: str) -> str:
        try:
            n = os.path.getsize(path)
        except OSError:
            return ""
        for unit in ("B", "KB", "MB", "GB"):
            if n < 1024:
                return f"{n:.0f}{unit}"
            n /= 1024.0
        return f"{n:.1f}TB"

    def load_chat_history(self, limit: int = 60):
        """启动时把本机聊天天记录读回气泡区（只读最近 limit 条）。"""
        import json
        path = self._chat_file()
        if not os.path.exists(path):
            return
        rows = []
        try:
            from collections import deque
            # v3.0.4：只留最后几百条在内存里，历史文件几千行也不用整份读进来
            rows = deque(maxlen=max(limit * 4, 240))
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        continue
            rows = list(rows)
        except OSError:
            return
        # v3.0.0：老版本「双发」在历史文件里留下了成对的重复条目，加载时把相邻重复合并
        dedup = []
        for it in rows:
            if (dedup and it.get("role") == dedup[-1].get("role")
                    and (it.get("text") or "") == (dedup[-1].get("text") or "")
                    and bool(it.get("attach")) == bool(dedup[-1].get("attach"))):
                continue
            dedup.append(it)
        rows = dedup
        self._loading = True
        try:
            for it in rows[-limit:]:
                self.append_chat(it.get("role", "pet"), it.get("text", ""), it.get("attach", "") or "")
        finally:
            self._loading = False

    def set_chat_status(self, text: str):
        self.chat_status.setText(text)

    def set_tomato(self, text: str):
        self.lbl_tomato.setText(text)

    # ================= v2.0.0：语音人格 / 记忆知识 / 安全 / 账号 / 定时 =================
    def _apply_llm_status(self, info: dict):
        """把本地模型状态填进标签（可能晚一拍执行，见 refresh 里的延迟查询）。"""
        try:
            state = local_llm_status_text(info)
            backend = {"ollama": "Ollama", "dafeiyu_cpp": "dafeiyu.cpp",
                       "llama_cpp": "dafeiyu.cpp"}.get(
                info.get("backend", ""), info.get("backend", "") or "未定")
            extra = ""
            if info.get("backend") == "ollama":
                extra = "（Ollama 里还有：" + "、".join(
                    m["name"] for m in info.get("ollama", [])[:3]) + "）"
            self.lbl_llm.setText(
                f"状态：{state}｜后端：{backend}｜模型：{info.get('model') or '无'}"
                f"｜端口 {info.get('port', '')}{extra}")
            self.chk_llm.setChecked(bool(self.ctl.config.get("llm_prefer_local", False)))
        except Exception:  # noqa: BLE001
            pass

    def _refresh_v2(self):
        ctl = self.ctl
        # 人格与语音
        try:
            key = ctl.config.get("persona", pers.DEFAULT_PERSONA)
            i = self.cmb_persona.findData(key)
            if i >= 0 and self.cmb_persona.currentIndex() != i:
                self.cmb_persona.blockSignals(True)
                self.cmb_persona.setCurrentIndex(i)
                self.cmb_persona.blockSignals(False)
            p = pers.get(key) or {}
            note = p.get("voice_note", "")
            self.lbl_persona_note.setText(
                "音色：" + pers.voice_label(key) + (f"\n{note}" if note else ""))
            self.chk_tts.setChecked(bool(ctl.config.get("tts_on")))
            self.chk_tts_online.setChecked(bool(ctl.config.get("tts_online", True)))
        except Exception:  # noqa: BLE001
            pass
        # 本地模型
        try:
            if getattr(ctl, "_llm_info_cache", None):
                self._apply_llm_status(ctl.local_llm_info())
            else:
                # v3.0.22：查本地模型要连 Ollama/本地服务，实测 0.6s；先让窗口画出来，
                # 下一轮事件循环再填状态，别让「首次打开」卡在这一行
                self.lbl_llm.setText("状态：正在查本地模型…")
                QTimer.singleShot(0, lambda: self._apply_llm_status(ctl.local_llm_info()))
        except Exception:  # noqa: BLE001
            pass
        # 硬件与模型推荐
        try:
            self._refresh_hw()
        except Exception:  # noqa: BLE001
            pass
        # 知识库上云开关
        try:
            if hasattr(self, "chk_kb_cloud"):
                self.chk_kb_cloud.blockSignals(True)
                self.chk_kb_cloud.setChecked(bool(ctl.config.get("kb_cloud", False)))
                self.chk_kb_cloud.blockSignals(False)
        except Exception:  # noqa: BLE001
            pass
        # 语音命令入口
        try:
            if hasattr(self, "lbl_voice"):
                has = self.ctl.asr.mic_available() if getattr(self.ctl, "asr", None) else False
                backend = getattr(getattr(self.ctl, "asr", None), "backend_name", "sapi")
                self.lbl_voice.setText(
                    ("麦克风：已检测到，按 Ctrl+Alt+V 或点按钮说一句"
                     if has else "麦克风：没检测到，检查设备或系统麦克风权限")
                    + f"（识别后端：{backend}）")
        except Exception:  # noqa: BLE001
            pass
        # 记忆与知识库：面板不再展示，只在托盘「打开数据目录」里本地查看，这里跳过
        if getattr(self, "lbl_mem", None) is not None:
            try:
                facts = ctl.memory_facts()
                self.lbl_mem.setText(
                    f"已记住 {ctl.memory_count()} 条对话、{len(facts)} 条关于你的事实。")
                self.lst_facts.clear()
                for f in facts:
                    self.lst_facts.addItem(f"{f['key']}：{f['value']}")
            except Exception:  # noqa: BLE001
                pass
            try:
                st = ctl.kb_stats()
                self.lbl_kb.setText(
                    f"文档 {st.get('docs', 0)} 篇 / 片段 {st.get('chunks', 0)} 段 / "
                    f"{st.get('chars', 0)} 字")
                self.lst_kb.clear()
                for d in ctl.kb_docs():
                    self.lst_kb.addItem(f"{d['name']}（{d['chars']} 字）")
                    self.lst_kb.item(self.lst_kb.count() - 1).setData(Qt.UserRole, d["id"])
            except Exception:  # noqa: BLE001
                pass
        # 账号
        try:
            cur = ctl.account_name()
            self.lbl_acct.setText(f"当前账号：{cur}（数据只存本机）")
            self.lst_acct.clear()
            for a in ctl.account_list():
                mark = "● " if a["name"] == cur else "○ "
                self.lst_acct.addItem(mark + a["name"])
                self.lst_acct.item(self.lst_acct.count() - 1).setData(Qt.UserRole, a["slug"])
        except Exception:  # noqa: BLE001
            pass
        # 定时
        try:
            self.chk_night.setChecked(ctl.night_on())
            self.lst_sched.clear()
            for t in ctl.schedule_tasks():
                on = "开" if t.get("on", True) else "关"
                self.lst_sched.addItem(f"[{on}] {t.get('kind')} {t.get('when')} — {t.get('text')}")
                self.lst_sched.item(self.lst_sched.count() - 1).setData(Qt.UserRole, t.get("id"))
        except Exception:  # noqa: BLE001
            pass
        try:
            self.txt_usage.setPlainText(ctl.yesterday_report() or "昨天没有使用记录。")
        except Exception:  # noqa: BLE001
            pass
        try:
            self._refresh_models()
        except Exception:  # noqa: BLE001
            pass

    # ---- 模型库 ----
    def _add_model_item(self, text: str, role_id: str, info: dict):
        self.lst_models.addItem(text)
        item = self.lst_models.item(self.lst_models.count() - 1)
        item.setData(Qt.UserRole, role_id)
        item.setData(Qt.UserRole + 1, info)

    def _add_model_header(self, text: str):
        h = QListWidgetItem(text)
        h.setFlags(Qt.NoItemFlags)
        self.lst_models.addItem(h)

    def _refresh_models(self):
        """模型库分三段：Ollama（本机跑着就列）/ 已安装 gguf / 内置可下载。"""
        ctl = self.ctl
        try:
            local = ctl.local_models()
        except Exception:  # noqa: BLE001
            local = []
        # v3.0.7：本机 Ollama 里有模型时也列出来，否则用户会觉得“本地模型没扫到”
        try:
            import local_llm
            host = ctl.config.get("ollama_host", local_llm.OLLAMA_HOST)
            om = local_llm.ollama_models(host) if local_llm.ollama_alive(host) else []
            backend = "ollama" if (om and local_llm.ollama_alive(host)
                                   and local_llm.ollama_runtime_ok()
                                   and ctl.config.get("llm_backend", "auto") == "auto"
                                   and not ctl.llm.ollama_broken) else "dafeiyu_cpp"
        except Exception:  # noqa: BLE001
            om, backend = [], "dafeiyu_cpp"
        by_name = {m["name"]: m for m in local}
        cur = str(ctl.config.get("llm_model_file", "") or "")
        cur_o = str(ctl.config.get("ollama_model", "") or "")
        if backend == "ollama":
            _cur_txt = f"Ollama · {cur_o or '（自动挑一个）'}"
        else:
            _cur_txt = os.path.basename(cur) if cur else "（自动：按优先级取一个）"
        self.lbl_cur_model.setText(
            f"当前：{_cur_txt}（{'Ollama 后端' if backend == 'ollama' else '自带引擎 dafeiyu.cpp'}）"
            f"　本地 gguf {len(local)} 个" + (f"，Ollama 模型 {len(om)} 个" if om else ""))
        self.lbl_cur_model.setToolTip(
            "gguf 会在这几个目录里找：\n"
            + "\n".join(ctl.model_search_dirs()[:6])
            + "\n\n把 .gguf 丢进任意一个目录，点「刷新已安装」就能看到。\n"
            "本机装并启动着 Ollama 的话，Ollama 里的模型也会列在最上面。")
        # 后端下拉框同步实际配置（v3.0.9：老配置里的 ollama 一律显示成「自动」）
        try:
            _b = str(ctl.config.get("llm_backend", "auto") or "auto")
            if _b in ("llama_cpp", "ollama"):
                _b = "auto"
                if str(ctl.config.get("llm_backend", "")) != "auto":
                    ctl.config["llm_backend"] = "auto"
            _i = self.cmb_backend.findData(_b)
            if _i >= 0 and self.cmb_backend.currentIndex() != _i:
                self.cmb_backend.blockSignals(True)
                self.cmb_backend.setCurrentIndex(_i)
                self.cmb_backend.blockSignals(False)
        except Exception:  # noqa: BLE001
            pass
        # v3.0.9：调度状态一行看全
        try:
            st = ctl.llm.status()
            _bits = [f"引擎：{'已加载' if st['running'] else '未加载'}"]
            if st["model"]:
                _bits.append(st["model"])
            _bits.append(f"端口 {st['port']}" + ("（自动换的）" if st["port_auto"] else ""))
            if st["busy"]:
                _bits.append("正在推理（其它请求排队中）")
            if st["fallback"]:
                _bits.append("降级：" + st["fallback"][:80])
            if st["last_error"]:
                _bits.append("上次错误：" + st["last_error"][:80])
            if st["backend"] != "ollama":
                try:
                    if local_llm.ollama_alive(host) and not local_llm.ollama_runtime_ok():
                        _bits.append("Ollama：运行库缺失，已自动跳过")
                except Exception:  # noqa: BLE001
                    pass
            self.lbl_engine.setText(" · ".join(_bits))
            self.lbl_engine.setToolTip(
                "调配机制：同一时刻只跑一个请求（其余排队）；当前模型起不来会自动换下一个；"
                "端口被占用会自动换端口；连接断了会自动重启一次；空闲超时会自动卸载。")
        except Exception:  # noqa: BLE001
            pass
        self.lst_models.clear()

        # 〇、Ollama 模型
        if om:
            self._add_model_header(
                f"■ Ollama 里的模型（{len(om)} 个，选中后点「使用此模型」切过去）")
            for x in om:
                mark = "　← 当前" if x["name"] == cur_o else ""
                self._add_model_item(
                    f"[Ollama] {x['name']}　{x['size_gb']:.1f} GB{mark}",
                    "ollama:" + x["name"],
                    {"id": "ollama", "brand": "Ollama", "name": x["name"], "file": "",
                     "path": "", "size_mb": x["size_gb"] * 1024, "fits": True,
                     "ollama": True})

        # 一、已安装
        self._add_model_header(f"■ 已安装模型（{len(local)} 个，可直接用）")
        matched = set()
        for it in models_catalog.CATALOG:
            f = it.get("file")
            if f and f in by_name:
                matched.add(f)
                text = (f"[已安装] {it['brand']} · {it['name']}　"
                        f"{'可跑' if it['fits'] else '跑不动'}　"
                        f"{by_name[f]['size_mb']:.0f} MB")
                self._add_model_item(text, "local:" + by_name[f]["path"], it)
        for m in local:
            if m["name"] in matched:
                continue
            self._add_model_item(
                f"[已安装] 自定义 · {m['name']}　{m['size_mb']:.0f} MB　{m['dir']}",
                "local:" + m["path"],
                {"id": "custom", "brand": "自定义", "name": m["name"], "file": m["name"],
                 "path": m["path"], "size_mb": m["size_mb"], "fits": True, "custom": True})
        if not local:
            self._add_model_header("（还没有任何模型。可以下载下面的内置模型，或用「网络地址添加」）")

        # 二、内置可下载（已装的移到上面去了，这里不再重复）
        self._add_model_header("■ 内置模型（一键下载，走 hf-mirror）")
        pending = 0
        for it in models_catalog.CATALOG:
            f = it.get("file")
            if f and f in by_name:
                continue
            pending += 1
            mark = "可跑" if it["fits"] else "跑不动"
            text = (f"[{mark}] {it['brand']} · {it['name']}　"
                    f"{models_catalog.fmt_size(it['size_mb'])}")
            self._add_model_item(text, it["id"], it)
        if not pending:
            self._add_model_header("（内置模型都已装好）")

    def _cur_model_item(self):
        it = self.lst_models.currentItem()
        if it is None or not (it.flags() & Qt.ItemIsSelectable):
            self.lbl_dl.setText("先在上面选一个模型。")
            return None, None
        return it.data(Qt.UserRole), it.data(Qt.UserRole + 1) or {}

    def _dl_model(self):
        item_id, info = self._cur_model_item()
        if item_id is None:
            return
        if str(item_id).startswith("ollama:"):
            self.lbl_dl.setText("这是 Ollama 里的模型，已经在本地，直接点「使用此模型」即可。")
            return
        if str(item_id).startswith("local:"):
            self.lbl_dl.setText("这个模型已经在本地了，直接点「使用此模型」即可。")
            return
        if info.get("custom"):
            self.lbl_dl.setText("自定义模型已经在本地，无需再下载。")
            return
        if not models_catalog.can_download(info):
            self.lbl_dl.setText("这个模型本机跑不动（或只有分片），不提供下载；可以复制链接或打开仓库页。")
            return
        ok = self.ctl.download_model(item_id)
        self.lbl_dl.setText("开始下载…" if ok else "已有下载任务在进行。")

    def _cancel_dl(self):
        if self.ctl.cancel_download():
            self.lbl_dl.setText("正在取消…已下部分会保留，下次续传。")
        else:
            self.lbl_dl.setText("当前没有下载任务。")

    def _use_model(self):
        item_id, info = self._cur_model_item()
        if not item_id:
            return
        if info.get("ollama"):
            # 切到 Ollama 后端，用这个名字
            try:
                ok = self.ctl.use_ollama_model(info["name"])
            except Exception as e:  # noqa: BLE001
                self.lbl_dl.setText(f"切换失败：{e}")
                return
            self.lbl_dl.setText(
                f"已切成 Ollama · {info['name']}，下次说话就用它。" if ok
                else "Ollama 里没有这个模型。")
            self._refresh_v2()
            return
        name = info.get("path") or info.get("file") or ""
        if not name:
            self.lbl_dl.setText("这个模型没有单文件 GGUF，不能直接切换。")
            return
        try:
            ok = self.ctl.use_model(name)
        except Exception as e:  # noqa: BLE001
            self.lbl_dl.setText(f"切换失败：{e}")
            return
        self.lbl_dl.setText("已切换，重启本地模型后生效。" if ok else "本地没找到这个文件，先下载。")
        self._refresh_v2()

    def _del_model(self):
        item_id, info = self._cur_model_item()
        if not item_id:
            return
        if info.get("ollama"):
            self.lbl_dl.setText("这是 Ollama 里的模型，程序不替你删；要删请在命令行跑 ollama rm " + info["name"])
            return
        name = info.get("path") or info.get("file") or ""
        if not name:
            self.lbl_dl.setText("这个模型没有单文件，无需删除。")
            return
        try:
            freed = self.ctl.delete_model(name)
        except Exception as e:  # noqa: BLE001
            self.lbl_dl.setText(f"删除失败：{e}")
            return
        self.lbl_dl.setText(f"已删除，释放 {freed:.0f} MB。" if freed else "本地没有这个文件。")
        self._refresh_v2()

    def _copy_link(self):
        item_id, info = self._cur_model_item()
        if item_id is None:
            return
        url = info.get("url") or info.get("repo") or ""
        if not url:
            self.lbl_dl.setText("这个模型没有下载链接（已经在本地）。")
            return
        try:
            self.ctl.app.clipboard().setText(url)
            self.lbl_dl.setText("链接已复制：" + url)
        except Exception:  # noqa: BLE001
            self.lbl_dl.setText(url)

    def _open_repo(self):
        item_id, info = self._cur_model_item()
        if item_id is None:
            return
        url = info.get("repo") or ""
        if url:
            QDesktopServices.openUrl(QUrl(url))
            self.lbl_dl.setText("已在浏览器打开仓库页：" + url)
        else:
            self.lbl_dl.setText("这个条目没有仓库页（本地自定义模型）。")

    def _add_model_url(self):
        """联网添加：把任意 https 直链的 .gguf 下到 runtime/models，自动出现在「已安装」。"""
        url = (self.ed_model_url.text() or "").strip()
        if not url:
            self.lbl_dl.setText("先在输入框粘贴一个 .gguf 直链（https://…），或 hf-mirror 的仓库页地址。")
            return
        ok, msg = self.ctl.download_model_url(url)
        self.lbl_dl.setText(msg)
        if ok:
            self.pbar_model.setVisible(True)
        self.ed_model_url.clear()

    def _on_backend_change(self):
        """切本地推理后端（v3.0.9 只剩 auto / dafeiyu_cpp 两项）。"""
        try:
            v = self.cmb_backend.currentData() or "auto"
        except Exception:  # noqa: BLE001
            v = "auto"
        if v == "ollama":      # 老界面/老配置残留，一律当自动
            v = "auto"
        self.ctl.config["llm_backend"] = v
        self.ctl.save_config()
        try:
            self.ctl.llm.stop()
        except Exception:  # noqa: BLE001
            pass
        self.lbl_dl.setText({
            "auto": "已切「自动」：有可用 Ollama 先用它，跑不动会自己退回自带引擎。",
            "dafeiyu_cpp": "已切「只用自带引擎」：以后不碰 Ollama，直接用本地 gguf。",
        }.get(v, "已切换。"))
        self._refresh_v2()

    def _refresh_ollama_lib(self):
        """联网抓 Ollama 官方库（ollama.com/library），刷新模型清单与下载地址。"""
        self.lbl_dl.setText("正在联网抓 ollama.com/library …")
        self.lbl_dl.repaint()
        lib = []
        try:
            lib = self.ctl.ollama_library(refresh=True)
        except Exception as e:  # noqa: BLE001
            self.lbl_dl.setText(f"抓取失败：{e}")
            return
        self.lst_ollama.clear()
        for m in lib[:300]:
            it = QListWidgetItem(f"{m['name']}　{(m.get('desc') or '')[:60]}")
            it.setData(Qt.UserRole, m["name"])
            it.setToolTip(m.get("desc") or m["name"])
            self.lst_ollama.addItem(it)
        if lib:
            self.lbl_dl.setText(f"Ollama 官方库抓到 {len(lib)} 个模型。点一个会填进下面的输入框。")
        else:
            self.lbl_dl.setText("没抓到（网络不通或被拦）。也可以直接在输入框里写 名字:tag 下载。")

    def _pick_ollama_item(self, item):
        name = item.data(Qt.UserRole) or ""
        if not name:
            return
        self.ed_ollama_ref.setText(name)
        self.lbl_dl.setText(f"已选 {name}：在输入框补上 tag（如 {name}:latest 或 {name}:4b）再点下载。")

    def _dl_ollama(self):
        ref = (self.ed_ollama_ref.text() or "").strip()
        if not ref:
            self.lbl_dl.setText("先在输入框写模型名，比如 qwen3.5:4b。")
            return
        if ":" not in ref:
            # 没写 tag：先把可用 tag 列出来，别替用户默认下一个 6GB 的 latest
            try:
                ts = self.ctl.ollama_hub_tags(ref)
            except Exception:  # noqa: BLE001
                ts = []
            if ts:
                picks = "、".join(f"{ref}:{t['tag']}({t['size_gb']}G)" for t in ts[:6])
                self.lbl_dl.setText(f"{ref} 有这些 tag：{picks}　—— 在输入框带上 tag 再下载。")
                return
        ok, msg = False, ""
        try:
            ok, msg = self.ctl.download_ollama(ref)
        except Exception as e:  # noqa: BLE001
            msg = f"下载失败：{e}"
        self.lbl_dl.setText(msg)
        try:
            self.pbar_model.setVisible(bool(ok))
        except Exception:  # noqa: BLE001
            pass

    def _import_ollama(self):
        """把本机 Ollama 已下载的权重搬成 gguf（不联网、不启动 Ollama）。"""
        try:
            started = self.ctl.import_ollama_models()
        except Exception as e:  # noqa: BLE001
            self.lbl_dl.setText(f"导入失败：{e}")
            return
        self.lbl_dl.setText(
            "开始从本机 Ollama 搬权重（几个 GB，后台复制，完成后会自动刷新列表）…"
            if started else "已经有导入任务在跑，等它完成。")

    def _check_ollama(self):
        """真打一次小请求，告诉用户 Ollama 是能跑还是假活。"""
        try:
            ok, msg = self.ctl.check_ollama()
        except Exception as e:  # noqa: BLE001
            ok, msg = False, f"检查失败：{e}"
        self.lbl_dl.setText(("✔ " if ok else "✘ ") + msg)
        self._refresh_models()

    def _add_model_dir(self):
        """把用户自己放模型的文件夹加进搜索范围（任意盘都行）。"""
        from PySide6.QtWidgets import QFileDialog
        d = QFileDialog.getExistingDirectory(self, "选择放模型的文件夹（里面是 .gguf）")
        if not d:
            return
        dirs = self.ctl.config.get("llm_model_dirs") or []
        if isinstance(dirs, str):
            dirs = [dirs]
        norm = os.path.normcase(os.path.abspath(d))
        if any(os.path.normcase(os.path.abspath(x)) == norm for x in dirs):
            self.lbl_dl.setText("这个文件夹已经在搜索范围里了。")
            return
        dirs.append(d)
        self.ctl.config["llm_model_dirs"] = dirs
        self.ctl.save_config()
        self._refresh_v2()
        found = len(self.ctl.local_models())
        self.lbl_dl.setText(f"已加入：{d}　现在一共扫到 {found} 个模型。")

    def _open_model_dir(self):
        try:
            p = self.ctl.models_dir()
        except Exception:  # noqa: BLE001
            p = ""
        if p and os.path.isdir(p):
            QDesktopServices.openUrl(QUrl.fromLocalFile(p))
            self.lbl_dl.setText("已打开模型目录：" + p)
        else:
            self.lbl_dl.setText("模型目录还没建出来（先下过任意一个模型就会生成）。")

    def on_model_progress(self, item_id: str, got: int, total: int):
        if not self.pbar_model.isVisible():
            self.pbar_model.setVisible(True)
        self.pbar_model.setMaximum(max(1, total))
        self.pbar_model.setValue(got)
        mb = got / 1048576
        tb = total / 1048576
        sp = float(getattr(self.ctl, "dl_speed", 0.0) or 0.0) / 1048576   # bytes/s -> MB/s
        eta = ""
        if sp > 0 and total > got:
            rest = (total - got) / sp
            eta = f"　剩余约 {int(rest // 60)} 分 {int(rest % 60)} 秒"
        self.lbl_dl.setText(f"下载中 {item_id}：{mb:.0f} / {tb:.0f} MB　{sp:.1f} MB/s{eta}")

    # ---- 语音人格 ----
    def _on_persona_change(self, idx: int):
        key = self.cmb_persona.itemData(idx)
        if key:
            self.ctl.set_persona(key)
            p = pers.get(key) or {}
            if getattr(self, "sl_pitch", None) is not None:
                self.sl_pitch.setValue(int(p.get("pitch", 0)))
                self.sl_rate.setValue(int(p.get("rate", 0)))
                self.sl_vol.setValue(int(p.get("volume", 100)))
            self._refresh_v2()

    # ---- 联网音色实验台：拉取音色 → 试听 → 指令微调 → 存为我的音色 ----
    def _sync_vparams(self):
        try:
            p, r, v = self.sl_pitch.value(), self.sl_rate.value(), self.sl_vol.value()
            self.lbl_vparams.setText(
                f"当前参数：音高 {p:+d}Hz　语速 {r:+d}%　音量 {v}"
                f"　（指令里写「音高 {p}」「语速 {r}」「音量 {v}」可直接定值）")
        except Exception:  # noqa: BLE001
            pass

    def _rebuild_persona_combo(self):
        cur = self.cmb_persona.currentData()
        self.cmb_persona.blockSignals(True)
        self.cmb_persona.clear()
        for key, name in pers.persona_index():
            p = pers.get(key)
            tag = "真音色" if p.get("real_voice") else "近似音色"
            self.cmb_persona.addItem(f"{name}　[{tag}]", key)
        idx = self.cmb_persona.findData(cur)
        if idx >= 0:
            self.cmb_persona.setCurrentIndex(idx)
        self.cmb_persona.blockSignals(False)

    def _fetch_voice_list(self):
        w = getattr(self, "_vl_worker", None)
        if w is not None and w.isRunning():
            self.lbl_vnote.setText("正在拉取音色库，稍等…")
            return
        self.lbl_vnote.setText("正在联网拉取微软音色库…")
        self._vl_worker = _VoiceListWorker()
        self._vl_worker.got.connect(self._on_voice_list)
        self._vl_worker.err.connect(lambda m: self.lbl_vnote.setText("拉取失败：" + m))
        self._vl_worker.start()

    def _on_voice_list(self, voices):
        zh = [v for v in voices if str(v.get("Locale", "")).lower().startswith("zh")]
        other = [v for v in voices if v not in zh]
        self.cmb_net_voice.clear()
        for v in zh + other:
            name = v.get("ShortName") or v.get("Name") or ""
            g = {"Female": "女", "Male": "男"}.get(str(v.get("Gender", "")), "")
            self.cmb_net_voice.addItem(f"{name}　{v.get('Locale', '')}　{g}", name)
        self.lbl_vnote.setText(
            f"拉到 {len(voices)} 个音色（中文 {len(zh)} 个排在最前）。选一个点「试听选中」。")

    def _voice_persona(self):
        spk = self.cmb_net_voice.currentData() or ""
        if not spk:
            # 列表刚拉回来时默认停在占位项，往下找第一个真实音色
            for i in range(self.cmb_net_voice.count()):
                d = self.cmb_net_voice.itemData(i) or ""
                if d:
                    spk = d
                    self.cmb_net_voice.setCurrentIndex(i)
                    break
        if not spk:
            return None
        return {"voice": spk, "rate": int(self.sl_rate.value()),
                "pitch": int(self.sl_pitch.value()),
                "volume": int(self.sl_vol.value()), "real_voice": True}

    def _preview_net_voice(self):
        p = self._voice_persona()
        if not p:
            self.lbl_vnote.setText("先点「拉取音色列表」并选一个音色。")
            return
        if not self.chk_tts.isChecked():
            self.chk_tts.setChecked(True)
        self.ctl.config["tts_online"] = self.chk_tts_online.isChecked()
        text = "我是你的鲸鱼娘。这个声音，你听着顺耳吗？"
        try:
            self.ctl.tts.say(text, p, force=True)
        except Exception as e:  # noqa: BLE001
            self.lbl_vnote.setText(f"合成失败：{e}")
            return
        self.lbl_vnote.setText(
            f"试听：{p['voice']}　音高 {p['pitch']:+d}Hz　语速 {p['rate']:+d}%　"
            f"音量 {p['volume']}")

    def _apply_voice_cmd(self):
        cmd = (self.ed_voice_cmd.text() or "").strip()
        if not cmd:
            self.lbl_vnote.setText("先写一句优化指令，比如「再尖一点」「慢 10%」「音量 60」。")
            return
        p, r, v, notes = voice_tweak.parse(
            cmd, self.sl_pitch.value(), self.sl_rate.value(), self.sl_vol.value())
        self.sl_pitch.setValue(p)
        self.sl_rate.setValue(r)
        self.sl_vol.setValue(v)
        self.lbl_vnote.setText("指令：" + cmd + "\n" + "；".join(notes)
                               + "\n点「试听选中」听效果，满意再「存为我的音色」。")

    def _reset_vparams(self):
        self.sl_pitch.setValue(0)
        self.sl_rate.setValue(0)
        self.sl_vol.setValue(80)
        self.lbl_vnote.setText("参数已还原默认：音高 0 / 语速 0 / 音量 80。")

    def _save_net_voice(self):
        p = self._voice_persona()
        if not p:
            self.lbl_vnote.setText("先拉取音色列表并选一个音色，再保存。")
            return
        short = self.cmb_net_voice.currentText().split("　")[0]
        key = "mine_" + p["voice"].replace("-", "_")
        entry = {"key": key, "name": f"我的 · {short}", "voice": p["voice"],
                 "rate": p["rate"], "pitch": p["pitch"], "volume": p["volume"]}
        items = [x for x in (self.ctl.config.get("custom_voices") or [])
                 if x.get("key") != key]
        items.append(entry)
        self.ctl.config["custom_voices"] = items
        try:
            self.ctl.save_config()
        except Exception:  # noqa: BLE001
            pass
        pers.register_custom(items)
        self._rebuild_persona_combo()
        idx = self.cmb_persona.findData(key)
        if idx >= 0:
            self.cmb_persona.setCurrentIndex(idx)
            self._on_persona_change(idx)
        self.lbl_vnote.setText(
            f"已存为「{entry['name']}」并切过去。参数：音高 {p['pitch']:+d}Hz / "
            f"语速 {p['rate']:+d}% / 音量 {p['volume']}。想再调就输指令，改完重存覆盖。")

    def _preview_persona(self):
        key = self.cmb_persona.currentData() or pers.DEFAULT_PERSONA
        p = pers.get(key) or {}
        text = p.get("greeting", "你好呀，我是大肥鱼。")
        if isinstance(text, (list, tuple)):     # 自定义人格的 greeting 可能是列表
            text = text[0] if text else ""
        text = pers.dialectize(str(text or "你好呀，我是大肥鱼。"), key)
        if not self.chk_tts.isChecked():
            self.chk_tts.setChecked(True)     # 试听要开语音
        self.ctl.config["tts_online"] = self.chk_tts_online.isChecked()
        try:
            self.ctl.tts.say(text, pers.get(key) or {})
            self.lbl_persona_note.setText(f"试听：{text}")
        except Exception as e:  # noqa: BLE001
            self.lbl_persona_note.setText(f"合成失败：{e}")

    def _on_tts_toggle(self, v: bool):
        self.ctl.set_tts(bool(v), self.chk_tts_online.isChecked())

    def _clear_tts_cache(self):
        try:
            n = self.ctl.tts.clear_cache()
            self.lbl_persona_note.setText(f"已清理语音缓存 {n} 个文件。")
        except Exception as e:  # noqa: BLE001
            self.lbl_persona_note.setText(f"清理失败：{e}")

    def _start_llm(self):
        self.ctl.start_local_llm()
        self.lbl_llm.setText("正在加载模型（首次约 20–60 秒，CPU 推理偏慢）……")

    def _stop_llm(self):
        self.ctl.stop_local_llm()
        self._refresh_v2()

    def _refresh_llm(self):
        self._refresh_v2()

    def _on_llm_toggle(self, v: bool):
        # v3.0.25：这个勾只表示“优先本地”，不再兼任“允许本地兜底”
        self.ctl.config["llm_prefer_local"] = bool(v)
        self.ctl.config["llm_on"] = True
        self.ctl.save_config()

    def _on_kb_cloud_toggle(self, v: bool):
        self.ctl.config["kb_cloud"] = bool(v)
        self.ctl.save_config()

    def _on_unload_changed(self, v: int):
        self.ctl.config["llm_idle_unload_min"] = int(v)
        self.ctl.save_config()

    # ---- 记忆 / 知识库 ----
    def _forget_memory(self):
        n = self.ctl.forget_memory()
        self.lbl_mem.setText(f"已清空 {n} 条记忆。")
        self._refresh_v2()

    def _refresh_memory(self):
        self._refresh_v2()

    def _import_kb(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "选择导入知识库的文件", "",
            "文本文件 (*.txt *.md *.markdown *.csv *.log);;所有文件 (*)")
        if not path:
            return
        res = self.ctl.import_knowledge(path)
        self.lbl_kb.setText(
            f"{os.path.basename(path)}：导入 {res.get('chunks', 0)} 段 / {res.get('chars', 0)} 字"
            if res.get("ok") else f"导入失败：{res.get('error', '未知原因')}")
        self._refresh_v2()

    def _remove_kb(self):
        it = self.lst_kb.currentItem()
        if it is None:
            return
        self.ctl.remove_kb_doc(it.data(Qt.UserRole))
        self._refresh_v2()

    # ---- 安全体检 ----
    def _run_scan(self):
        self.txt_scan.setPlainText("正在检查……（只读，不改系统）")
        self.ctl.run_scan()

    def _update_signatures(self):
        started = self.ctl.update_signatures(silent=False)
        if started:
            self.txt_scan.append("已开始更新病毒库，完成后会提示……")
        else:
            self.txt_scan.append("更新任务已在运行，或无法启动更新。")

    def _refresh_voice(self):
        try:
            has = self.ctl.asr.mic_available() if getattr(self.ctl, "asr", None) else False
            backend = getattr(getattr(self.ctl, "asr", None), "backend_name", "sapi")
            self.lbl_voice.setText(
                ("麦克风：已检测到" if has else "麦克风：没检测到，检查设备或系统权限")
                + f"（识别后端：{backend}）")
        except Exception as e:  # noqa: BLE001
            self.lbl_voice.setText("语音模块不可用：" + str(e)[:50])

    def _open_defender(self):
        QDesktopServices.openUrl(QUrl("windowsdefender://threat"))

    # ---------- v3.0.10 安全管家 ----------
    def _guard_selftest(self):
        """v3.0.20：自测扫描链路——EICAR 规则层 + 端到端 + 无害对照，顺手报名单规模。"""
        import guard_core as gc
        try:
            st = gc.eicar_selftest()
        except Exception as e:  # noqa: BLE001
            self.lbl_guard.setText(f"自测跑不起来：{e}")
            return
        passed = bool(st.get("rule_match")) and (st.get("eicar_hits") or st.get("blocked") == "system") \
            and not st.get("clean_hits")
        lists = gc.load_hash_lists()
        self.lbl_guard.setText(
            f"{'自测通过' if passed else '自测未通过'}：规则认出 EICAR={st['rule_match']}，"
            f"落盘检出 {st['eicar_hits']} 条 / {st['eicar_score']} 分，"
            f"系统拦截={st['blocked'] or '无'}，无害对照误报 {st['clean_hits']} 条，"
            f"耗时 {st['ms']} ms（{st['rules']} 条规则）｜名单：黑 {len(lists['black'])} / 白 {len(lists['white'])}")

    def _open_guard_hashes(self):
        """打开哈希名单目录（首次会建好 black.txt / white.txt 并写说明头）。"""
        import guard_core as gc
        try:
            paths = gc.ensure_hash_dirs()
            os.startfile(os.path.dirname(paths["black"]))  # noqa: S606
        except Exception as e:  # noqa: BLE001
            self.lbl_guard.setText(f"打不开名单目录：{e}")

    def _guard_scan(self):
        ok = False
        try:
            ok = self.ctl.run_guard_scan()
        except Exception as e:  # noqa: BLE001
            self.lbl_guard.setText(f"扫描起不来：{e}")
            return
        if ok:
            self.btn_guard.setEnabled(False)
            self.lbl_guard.setText("正在扫……先读持久化点和进程，再解析落点目录里的可执行文件。")
        else:
            self.lbl_guard.setText("已经有一轮在跑了，等它出结果。")

    def on_guard_progress(self, pct: int, msg: str):
        try:
            self.lbl_guard.setText(f"{pct}% · {msg}")
        except Exception:  # noqa: BLE001
            pass

    def refresh_guard(self, rep: dict):
        """把扫描结果铺到表格：等级 / 对象 / 原因 / 规则。"""
        try:
            self.btn_guard.setEnabled(True)
        except Exception:  # noqa: BLE001
            pass
        if not rep:
            return
        rows = rep.get("findings") or []
        self.tbl_guard.setRowCount(0)
        colors = {"high": "#c0392b", "medium": "#c77c00", "low": "#4a6fa5", "info": "#666"}
        for f in rows[:200]:
            r = self.tbl_guard.rowCount()
            self.tbl_guard.insertRow(r)
            lvl = {"high": "高危", "medium": "中危", "low": "低危", "info": "提示"}.get(
                f.get("level", ""), f.get("level", ""))
            c0 = QTableWidgetItem(f"{lvl} {int(f.get('score', 0))}")
            c0.setForeground(QColor(colors.get(f.get("level", ""), "#333")))
            c1 = QTableWidgetItem(os.path.basename(str(f.get("target", ""))) or str(f.get("target", "")))
            # 完整对象存进 UserRole：显示只放文件名（长路径在窄列里会被省略成「C...」），
            # 隔离/定位都用 UserRole 里的真值，不能依赖可见文字
            c1.setData(Qt.UserRole, str(f.get("target", "")))
            c1.setToolTip(str(f.get("target", "")))
            c2 = QTableWidgetItem(str(f.get("why", ""))[:200])
            c3 = QTableWidgetItem(str(f.get("rule", "")))
            for col, it in enumerate((c0, c1, c2, c3)):
                self.tbl_guard.setItem(r, col, it)
        saved = rep.get("files") or {}
        tail = f"　报告：{os.path.basename(saved.get('md', ''))}" if saved.get("md") else ""
        self.lbl_guard.setText(
            f"扫完：风险分 {rep.get('score', 0)}/100（{rep.get('level', '')}）"
            f" · 线索 {len(rows)} 条（高危 {rep['counts']['high']} / 中危 {rep['counts']['medium']}）"
            f" · 查了 {rep.get('files_scanned', 0)} 个文件、{rep.get('processes_checked', 0)} 个进程"
            f" · {rep.get('elapsed_s', 0)}s{tail}")
        self.lbl_guard.setToolTip(str(saved.get("md", "")) or "报告目录：数据目录\\reports")

    def _guard_quarantine(self):
        """把表格当前行的对象移进隔离区（移走可恢复，不删文件）。"""
        row = self.tbl_guard.currentRow()
        if row < 0:
            self.lbl_guard.setText("先在表格里点一条要隔离的记录。")
            return
        it = self.tbl_guard.item(row, 1)
        target = (it.data(Qt.UserRole) if it else "") or (it.text() if it else "")
        if not target:
            self.lbl_guard.setText("这一行没有可隔离的文件对象（进程/注册表项不支持隔离）。")
            return
        import quarantine as qz
        res = qz.quarantine_file(target, reason="面板手动隔离")
        if res.get("ok"):
            self.lbl_guard.setText(f"已隔离并在隔离区留了可恢复副本：{target}")
        else:
            self.lbl_guard.setText(f"隔离没成：{res.get('error')}")

    def _open_quarantine(self):
        import quarantine as qz
        try:
            os.startfile(qz.qdir())  # noqa: S606
        except Exception as e:  # noqa: BLE001
            self.lbl_guard.setText(f"打不开隔离区：{e}")

    def _guard_defender(self):
        try:
            paths, quick = self.ctl.guard_defender()
        except Exception as e:  # noqa: BLE001
            self.lbl_guard.setText(f"交接失败：{e}")
            return
        if quick:
            self.lbl_guard.setText("没有可交接的高/中危文件，已让 Defender 做一次快速全盘扫描…")
        else:
            self.lbl_guard.setText(f"已把 {len(paths)} 个可疑文件交给 Defender 逐个深扫…")

    def on_defender_done(self, res: dict):
        ok = res.get("ok")
        msg = str(res.get("msg", ""))[:220].replace("\n", " ")
        self.lbl_guard.setText(("Defender 扫完了：" if ok else "Defender 那边没成：") + msg)

    def _guard_export(self):
        rep = getattr(self.ctl, "guard_report", None) or {}
        if not rep:
            self.lbl_guard.setText("还没扫描过，没有报告可导。")
            return
        try:
            import guard_core
            md = guard_core.report_markdown(rep)
        except Exception as e:  # noqa: BLE001
            self.lbl_guard.setText(f"生成报告失败：{e}")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "导出安全管家报告", os.path.join(os.path.expanduser("~"), "安全管家报告.md"),
            "Markdown (*.md);;文本 (*.txt)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(md)
            self.lbl_guard.setText(f"已导出：{path}")
        except OSError as e:
            self.lbl_guard.setText(f"写入失败：{e}")

    def _open_guard_reports(self):
        try:
            import guard_core
            d = os.path.join(guard_core._data_root(), "reports")
            os.makedirs(d, exist_ok=True)
            QDesktopServices.openUrl(QUrl.fromLocalFile(d))
            self.lbl_guard.setText(f"报告目录：{d}")
        except Exception as e:  # noqa: BLE001
            self.lbl_guard.setText(f"打不开目录：{e}")

    def refresh_scan(self, report: dict):
        if not report:
            return
        d = report.get("defender", {})
        dmap = [("ok", "可读取状态"), ("realtime", "实时防护"), ("enabled", "已启用"),
                ("sig_time", "病毒库更新"), ("last_scan", "上次扫描")]
        flags = {"True": "是", "False": "否"}
        lines_ = [f"体检时间：{report.get('checked_at', '')}", "", "【Windows Defender】"]
        for k, label in dmap:
            if k in d:
                v = d[k]
                if isinstance(v, bool):
                    v = flags[str(v)]
                lines_.append(f"  {label}：{v}")
        lines_ += ["", "【病毒库】"]
        av = report.get("av") or {}
        if av.get("ok"):
            stale = "  ⚠ 需更新" if av.get("stale") else "（已是最新）"
            lines_.append(f"  版本：{av.get('sig_ver') or '-'}{stale}")
            if av.get("sig_time"):
                lines_.append(f"  签名时间：{av['sig_time']}（{av.get('sig_age', 0)} 天前）")
            lines_.append(f"  引擎：{av.get('engine') or '-'}　平台：{av.get('platform') or '-'}")
            if av.get("quick"):
                lines_.append(f"  上次快扫：{av['quick']}")
        else:
            lines_.append(f"  读取失败：{av.get('reason') or '未知'}")
        lines_ += ["", "【防火墙】"]
        fw = report.get("firewall") or []
        if not fw:
            lines_.append("  读不到防火墙状态")
        else:
            names = {"Domain": "域网络", "Private": "专用网络", "Public": "公用网络"}
            for f in fw:
                if isinstance(f, dict):
                    lines_.append(f"  {names.get(f.get('name'), f.get('name'))}："
                                  f"{'已开启' if f.get('enabled') else '已关闭'}")
                else:
                    lines_.append(f"  · {f}")
        lines_ += ["", "【近 7 天拦截记录】"]
        th = report.get("threats") or {}
        items = th.get("items") or []
        if items:
            for t in items[:10]:
                lines_.append(f"  · {t.get('time', '')}　{t.get('name', '')}"
                              f"（处置成功={t.get('action', '')}）")
        else:
            lines_.append("  " + (th.get("note") or "没有拦截记录"))
        lines_ += ["", "【开机自启项】"]
        for s in report.get("startup", [])[:20]:
            if isinstance(s, dict):
                scope = "系统级" if s.get("system") else "用户级"
                lines_.append(f"  · {s.get('name', '?')}（{scope}）")
            else:
                lines_.append(f"  · {s}")
        lines_ += ["", "【监听的可疑端口】"]
        ports = report.get("ports", [])
        if ports:
            for p in ports:
                if isinstance(p, dict):
                    lines_.append(f"  · {p.get('port')}　{p.get('desc', '')}（进程 {p.get('pid')}）")
                else:
                    lines_.append(f"  · {p}")
        else:
            lines_.append("  未发现常见后门端口")
        lines_ += ["", "【可疑进程】"]
        procs = report.get("suspect", [])
        if procs:
            for p in procs:
                lines_.append(f"  · {p}")
        else:
            lines_.append("  未发现明显可疑进程")
        lines_ += ["", "【系统攻击面（只读）】"]
        po = report.get("posture") or {}
        uac = po.get("uac") or {}
        rdp = po.get("rdp") or {}
        smb1 = po.get("smb1") or {}
        rr = po.get("remote_registry") or {}
        if uac.get("ok"):
            lines_.append("  UAC：" + ("已开启" if uac.get("enabled") else "已关闭 ⚠")
                          + (f"（提权提示={uac.get('consent')}）" if uac.get("consent") is not None else ""))
        else:
            lines_.append("  UAC：读不到")
        if rdp.get("ok"):
            lines_.append("  远程桌面：" + ("已开启 ⚠" if rdp.get("enabled") else "已关闭"))
        else:
            lines_.append("  远程桌面：读不到")
        if smb1.get("ok"):
            lines_.append("  SMBv1：" + ("已禁用" if smb1.get("disabled") else "未禁用 ⚠"))
        else:
            lines_.append("  SMBv1：未安装/读不到")
        if rr.get("ok"):
            rr_starts = {0: "自动", 1: "系统", 2: "自动", 3: "手动", 4: "已禁用"}
            lines_.append("  RemoteRegistry：" + rr_starts.get(rr.get("start"), str(rr.get("start"))))
        else:
            lines_.append("  RemoteRegistry：读不到")
        lines_.append("")
        guest = po.get("guest") or {}
        if guest.get("ok"):
            if not guest.get("present"):
                lines_.append("  Guest 账户：不存在/已移除")
            else:
                lines_.append("  Guest 账户：" + ("已禁用" if not guest.get("enabled") else "启用中 ⚠"))
        else:
            lines_.append("  Guest 账户：读不到")
        auto = po.get("autoplay") or {}
        if auto.get("ok"):
            lines_.append("  自动播放：" + ("已关闭" if auto.get("disabled") else "未显式关闭 ⚠")
                          + (f"（用户开关={auto.get('user_disabled')}，策略={auto.get('policy')}）"
                             if auto.get("policy") is not None else ""))
        else:
            lines_.append("  自动播放：读不到")
        wsh = po.get("wsh") or {}
        if wsh.get("ok"):
            lines_.append("  WSH 脚本宿主：" + ("已禁用" if wsh.get("disabled") else "可用 ⚠"))
        else:
            lines_.append("  WSH 脚本宿主：读不到")
        om = po.get("office_macros") or {}
        if om.get("ok"):
            bad = om.get("unsafe") or []
            if bad:
                lines_.append("  Office 宏：" + "、".join(f"{a['app']} {a['version']} 启用所有宏 ⚠"
                                                       for a in bad))
            else:
                lines_.append(f"  Office 宏：已读取 {len(om.get('apps') or [])} 个应用，未发现“启用所有宏”")
        else:
            lines_.append("  Office 宏：未安装/读不到")
        pv = po.get("office_protected_view") or {}
        if pv.get("ok"):
            bad = pv.get("unsafe") or []
            if bad:
                names = "、".join(
                    f"{a['app']} {a['version']}（" + "/".join(x[0] for x in a["disabled"]) + "）"
                    for a in bad)
                lines_.append("  Office 受保护视图：关闭 " + names + " ⚠")
            else:
                lines_.append(f"  Office 受保护视图：已读取 {len(pv.get('apps') or [])} 个应用，未发现关闭")
        else:
            lines_.append("  Office 受保护视图：未安装/读不到")
        el = po.get("event_logs") or {}
        if el.get("ok"):
            sec = next((x for x in (el.get("items") or []) if x.get("name") == "Security"), None)
            if sec:
                lines_.append(f"  Security 日志：{sec.get('max_mb')} MB / {sec.get('mode')}"
                              f" / {sec.get('records')} 条")
            else:
                lines_.append("  Security 日志：" + (el.get("security_reason") or "需要管理员权限才能读取"))
        else:
            lines_.append("  Security 日志：读不到")
        if el.get("ok"):
            for log_name in ("System", "Application"):
                item = next((x for x in (el.get("items") or [])
                             if x.get("name") == log_name), None)
                if item:
                    lines_.append(f"  {log_name} 日志：{item.get('max_mb')} MB / {item.get('mode')}"
                                  f" / {item.get('records')} 条")
        lines_ += ["", f"综合评分：{report.get('score', '-')}/100"]
        kr = report.get("knowledge_rules") or {}
        krs = kr.get("summary") or {}
        if krs:
            lines_.append(
                f"知识规则：{krs.get('total', 0)} 条"
                f"（自动 {krs.get('auto', 0)} / 人工核对 {krs.get('manual', 0)}）"
                f"，命中 {krs.get('hit', 0)} 条"
            )
        for issue in report.get("issues", []):
            text = issue.get("text", "") if isinstance(issue, dict) else str(issue)
            level = {"warn": "需注意", "info": "提示"}.get(
                issue.get("level") if isinstance(issue, dict) else "", "")
            rule = issue.get("rule") if isinstance(issue, dict) else ""
            rule_tag = f"[规则 {rule}] " if rule else ""
            lines_.append(f"· {rule_tag}{('[' + level + '] ') if level else ''}{text}")
        try:
            import security_cards
            cards = security_cards.relevant_cards(report, limit=2)
            if cards:
                lines_ += ["", "【安全管家·相关防守知识】"]
                for c in cards:
                    lines_.append(f"· {c['title']}")
                    lines_.append("  " + c["summary"])
                    lines_.append("  看什么：" + "；".join(c["signals"]))
                    lines_.append("  怎么防：" + "；".join(c["defense"]))
                    lines_.append("  依据：" + c["source"])
        except Exception:  # noqa: BLE001
            pass
        self.txt_scan.setPlainText("\n".join(lines_))

    # ---- 账号 / 形态 ----
    def _on_form_change(self, idx: int):
        form = self.cmb_form.itemData(idx)
        if form:
            self.ctl.set_form(form)

    def _new_account(self):
        name = self.ed_acct.text().strip()
        if not name:
            self.lbl_acct.setText("先填个账号名字。")
            return
        copy = self.findChild(QCheckBox, "chk_copy_acct")
        ok = self.ctl.new_account(name, bool(copy.isChecked()) if copy else False)
        self.lbl_acct.setText("已创建，选中后点「切换」即可使用。" if ok else "创建失败。")
        self._refresh_v2()

    def _switch_account(self):
        it = self.lst_acct.currentItem()
        if it is None:
            return
        ok = self.ctl.switch_account(it.data(Qt.UserRole))
        self.lbl_acct.setText("切换成功。" if ok else "切换失败。")
        self._refresh_v2()

    def _rename_account(self):
        it = self.lst_acct.currentItem()
        name = self.ed_acct.text().strip()
        if it is None or not name:
            self.lbl_acct.setText("选中一个账号并填新名字。")
            return
        ok = self.ctl.rename_account(it.data(Qt.UserRole), name)
        self.lbl_acct.setText("已改名。" if ok else "改名失败。")
        self._refresh_v2()

    def _delete_account(self):
        it = self.lst_acct.currentItem()
        if it is None:
            return
        ok = self.ctl.delete_account(it.data(Qt.UserRole))
        self.lbl_acct.setText("已删除。" if ok else "至少保留一个账号。")
        self._refresh_v2()

    # ---- 定时 ----
    def _add_sched(self):
        kind = self.cmb_sched_kind.currentData() or "daily"
        when = self.ed_sched_when.text().strip()
        text = self.ed_sched_text.text().strip()
        if not when or not text:
            return
        self.ctl.add_schedule(kind, when, text)
        self.ed_sched_text.clear()
        self._refresh_v2()

    def _del_sched(self):
        it = self.lst_sched.currentItem()
        if it is None:
            return
        self.ctl.remove_schedule(it.data(Qt.UserRole))
        self._refresh_v2()

    def _toggle_sched(self):
        it = self.lst_sched.currentItem()
        if it is None:
            return
        cur_on = it.text().startswith("[开]")
        self.ctl.toggle_schedule(it.data(Qt.UserRole), not cur_on)
        self._refresh_v2()

    def _refresh_usage(self):
        self.txt_usage.setPlainText(self.ctl.yesterday_report() or "昨天没有使用记录。")

