"""Vue 3 control center hosted by PySide6 QWebEngineView.

The legacy QWidget control center remains available in wechat_bot_gui_dev.py.
This host exposes the existing local runtime through Qt WebChannel and keeps
the Vue application independent from Windows APIs and filesystem details.
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
import http.server
import mimetypes
from urllib.parse import unquote, urlsplit
from typing import Any

from PySide6.QtCore import QFile, QIODevice, QObject, QTimer, QUrl, Qt, Signal, Slot
from PySide6.QtGui import QIcon
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication, QFileDialog, QMainWindow, QMenu, QSystemTrayIcon

import wechat_bot_gui_dev as legacy


BASE_DIR = legacy.WORKSPACE_DIR
# PyInstaller stores read-only bundled resources under _MEIPASS while user
# configuration and runtime data stay beside the executable.
FRONTEND_DIR = os.path.join(legacy.RESOURCE_DIR, "frontend", "dist")


class _FrontendServer:
    def __init__(self, directory: str):
        class FrontendHandler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                request_path = unquote(urlsplit(self.path).path)
                relative = request_path.lstrip("/") or "index.html"
                candidate = os.path.abspath(os.path.join(directory, relative.replace("/", os.sep)))
                root = os.path.abspath(directory)
                if not (candidate == root or candidate.startswith(root + os.sep)):
                    self.send_error(403)
                    return
                if not os.path.isfile(candidate):
                    self.send_error(404)
                    return
                try:
                    with open(candidate, "rb") as handle:
                        content = handle.read()
                    content_type = mimetypes.guess_type(candidate)[0] or "application/octet-stream"
                    self.send_response(200)
                    self.send_header("Content-Type", content_type)
                    self.send_header("Content-Length", str(len(content)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(content)
                except Exception:
                    self.send_error(500)

            def log_message(self, format_string, *args):
                return

        handler = FrontendHandler
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.server.daemon_threads = True
        self.server.allow_reuse_address = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server.server_address[1]}/index.html"

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


def _safe_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


class AppBridge(QObject):
    stateChanged = Signal(str)
    logAppended = Signal(str)
    toastRaised = Signal(str)
    sandboxFinished = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._gui = legacy.WeChatBotGUI()
        self._monitor_timer = QTimer(self)
        self._monitor_timer.timeout.connect(self._emit_state)
        self._monitor_timer.start(1200)
        self._last_log_size = 0

    def _window(self) -> QMainWindow | None:
        parent = self.parent()
        return parent if isinstance(parent, QMainWindow) else None

    @Slot()
    def startWindowDrag(self) -> None:
        window = self._window()
        if window and window.windowHandle():
            window.windowHandle().startSystemMove()

    @Slot()
    def minimizeWindow(self) -> None:
        window = self._window()
        if window:
            window.showMinimized()

    @Slot()
    def toggleMaximizeWindow(self) -> None:
        window = self._window()
        if window:
            window.showNormal() if window.isMaximized() else window.showMaximized()

    @Slot()
    def closeWindow(self) -> None:
        window = self._window()
        if window:
            window.close()

    @Slot(result=str)
    def getPromptCatalog(self) -> str:
        return _safe_json(getattr(legacy, "DEFAULT_PROMPTS", {}))

    @Slot(result=str)
    def getPersonaQuickTemplates(self) -> str:
        return _safe_json(getattr(legacy, "PERSONA_QUICK_TEMPLATES", {}))

    @Slot(str, str, result=bool)
    def addKnowledgeNote(self, title: str, body: str) -> bool:
        if not legacy.kb_engine:
            return False
        try:
            legacy.kb_engine.get_manager().add_text_note(title, body)
            self._emit_state()
            return True
        except Exception as exc:
            self.toastRaised.emit(f"保存知识库笔记失败：{exc}")
            return False

    @Slot(str, bool, result=bool)
    def toggleKnowledgeDocument(self, doc_id: str, enabled: bool) -> bool:
        if not legacy.kb_engine:
            return False
        try:
            result = legacy.kb_engine.get_manager().toggle_document(doc_id, enabled)
            self._emit_state()
            return result is not None
        except Exception as exc:
            self.toastRaised.emit(f"切换知识库文档失败：{exc}")
            return False

    @Slot(str, result=str)
    def previewKnowledgeDocument(self, doc_id: str) -> str:
        if not legacy.kb_engine:
            return ""
        doc = legacy.kb_engine.get_manager().get_document(doc_id)
        if not doc:
            return ""
        chunks = doc.get("chunks") or []
        return _safe_json({"name": doc.get("name", ""), "chunks": chunks[:12]})

    @Slot(str, result=str)
    def searchKnowledge(self, query: str) -> str:
        if not legacy.kb_engine or not query.strip():
            return ""
        try:
            cfg = self._gui.config_data.get("knowledge_base") or {}
            return _safe_json(legacy.kb_engine.retrieve_for_query(query.strip(), cfg))
        except Exception as exc:
            return _safe_json({"error": str(exc)})

    @Slot(result=bool)
    def openKnowledgeFolder(self) -> bool:
        if not legacy.kb_engine:
            return False
        try:
            folder = legacy.kb_engine.get_manager().kb_dir
            os.makedirs(folder, exist_ok=True)
            os.startfile(folder)
            return True
        except Exception as exc:
            self.toastRaised.emit(f"打开知识库目录失败：{exc}")
            return False

    @Slot(result=bool)
    def openLogFile(self) -> bool:
        try:
            os.startfile(legacy.LOG_FILE)
            return True
        except Exception as exc:
            self.toastRaised.emit(f"打开日志失败：{exc}")
            return False

    @Slot(result=bool)
    def clearLogs(self) -> bool:
        try:
            self._gui.clear_logs()
            self._emit_state()
            return True
        except Exception as exc:
            self.toastRaised.emit(f"清空日志失败：{exc}")
            return False

    @Slot(result=bool)
    def createDesktopShortcut(self) -> bool:
        try:
            self._gui.create_desktop_shortcut()
            return True
        except Exception as exc:
            self.toastRaised.emit(f"创建快捷方式失败：{exc}")
            return False

    def _state(self) -> dict[str, Any]:
        hwnd, version = legacy.get_wechat_hwnd(force_refresh=False)
        running, pid = self._gui.is_bot_running()
        offscreen = False
        minimized = False
        if hwnd:
            rect = legacy.wintypes.RECT()
            legacy.user32.GetWindowRect(hwnd, legacy.ctypes.byref(rect))
            minimized = bool(legacy.user32.IsIconic(hwnd))
            offscreen = not minimized and legacy._is_rect_offscreen(rect)
        config = self._gui.config_data
        knowledge = self._knowledge_state()
        return {
            "wx": {
                "connected": bool(hwnd),
                "version": f"{version}.x" if version else "",
                "hwnd": int(hwnd) if hwnd else None,
                "offscreen": offscreen,
                "minimized": minimized,
            },
            "bot": {
                "running": bool(running),
                "pid": int(pid) if pid else None,
                "paused": bool(running and minimized),
            },
            "config": config,
            "logs": self._read_log_tail(),
            "knowledge": knowledge,
            "promptCatalog": getattr(legacy, "DEFAULT_PROMPTS", {}),
            "personaQuickTemplates": getattr(legacy, "PERSONA_QUICK_TEMPLATES", {}),
        }

    def _refresh_legacy_ui(self) -> None:
        """Keep the hidden legacy window as a service host without forcing its pages visible."""
        try:
            self._gui.load_settings_to_ui()
        except Exception:
            pass

    def _knowledge_state(self) -> dict[str, Any]:
        if legacy.kb_engine is None:
            return {"enabled": True, "docs": [], "chunks": 0, "characters": 0}
        try:
            manager = legacy.kb_engine.get_manager()
            data = manager.list_documents()
            docs = data if isinstance(data, list) else []
            enabled_docs = [item for item in docs if item.get("enabled", True)]
            return {
                "enabled": bool((self._gui.config_data.get("knowledge_base") or {}).get("enabled", True)),
                "docs": docs,
                "chunks": sum(int(item.get("chunk_count", 0) or 0) for item in enabled_docs),
                "characters": sum(int(item.get("char_count", 0) or 0) for item in enabled_docs),
            }
        except Exception:
            return {"enabled": True, "docs": [], "chunks": 0, "characters": 0}

    def _read_log_tail(self) -> str:
        path = legacy.LOG_FILE
        if not os.path.exists(path):
            return ""
        try:
            with open(path, "rb") as handle:
                handle.seek(max(0, os.path.getsize(path) - 32768))
                return handle.read().decode("utf-8", errors="replace")
        except OSError:
            return ""

    def _emit_state(self) -> None:
        self.stateChanged.emit(_safe_json(self._state()))

    @Slot(result=str)
    def getState(self) -> str:
        return _safe_json(self._state())

    @Slot(str, result=bool)
    def saveConfig(self, payload: str) -> bool:
        try:
            data = json.loads(payload)
            if not isinstance(data, dict):
                return False
            self._gui.config_data = data
            ok = self._gui.save_config()
            if ok:
                self._refresh_legacy_ui()
                self.toastRaised.emit("配置已保存并生效")
                self._emit_state()
            return bool(ok)
        except Exception as exc:
            self.toastRaised.emit(f"保存配置失败：{exc}")
            return False

    @Slot(result=bool)
    def startBot(self) -> bool:
        self._gui.start_bot()
        self.toastRaised.emit("正在启动 AI 守护进程")
        QTimer.singleShot(900, self._emit_state)
        return True

    @Slot(result=bool)
    def stopBot(self) -> bool:
        self._gui.stop_bot()
        self.toastRaised.emit("正在停止 AI 守护进程")
        QTimer.singleShot(900, self._emit_state)
        return True

    @Slot(result=bool)
    def restartBot(self) -> bool:
        self._gui.restart_bot()
        self.toastRaised.emit("正在重启 AI 守护进程")
        QTimer.singleShot(900, self._emit_state)
        return True

    @Slot(result=bool)
    def toggleOffscreen(self) -> bool:
        self._gui.toggle_offscreen_wechat()
        QTimer.singleShot(300, self._emit_state)
        return True

    @Slot(result=str)
    def chooseKnowledgeFile(self) -> str:
        path, _ = QFileDialog.getOpenFileName(
            self._gui,
            "选择知识库文件",
            BASE_DIR,
            "Documents (*.txt *.md *.docx *.csv *.pdf);;All files (*.*)",
        )
        return path

    @Slot(str, result=bool)
    def addKnowledgeFile(self, path: str) -> bool:
        if not legacy.kb_engine or not path:
            return False
        try:
            legacy.kb_engine.get_manager().add_file(path)
            self.toastRaised.emit("知识库文档已加入索引")
            self._emit_state()
            return True
        except Exception as exc:
            self.toastRaised.emit(f"知识库导入失败：{exc}")
            return False

    @Slot(str, result=bool)
    def removeKnowledgeDocument(self, doc_id: str) -> bool:
        if not legacy.kb_engine:
            return False
        try:
            legacy.kb_engine.get_manager().delete_document(doc_id)
            self._emit_state()
            return True
        except Exception as exc:
            self.toastRaised.emit(f"删除知识库文档失败：{exc}")
            return False

    @Slot(str, str, str, result=str)
    def runSandboxTest(self, sender: str, message: str, image_path: str) -> str:
        config = self._gui.config_data
        oa = config.get("openai_api") or {}
        api_key = str(oa.get("api_key") or "").strip()
        if not api_key:
            return "❌ 请先在【AI 引擎】设置中填入有效的 API Key。"

        base = str(oa.get("api_base") or "https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1").rstrip("/")
        model = str(oa.get("model") or "deepseek-v4.1-flash-1214")
        prompt = str(config.get("system_prompt") or "请用自然微信口语回复。")
        url = base if base.endswith("/chat/completions") else f"{base}/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": f"好友【{sender or '测试好友'}】说：{message}"},
            ],
            "temperature": float(oa.get("temperature", 0.7) or 0.7),
        }
        def worker() -> None:
            try:
                response = legacy.requests.post(url, headers=headers, json=payload, timeout=12)
                if response.status_code != 200:
                    result = f"❌ API 请求失败（状态码 {response.status_code}）\n{response.text[:500]}"
                else:
                    data = response.json()
                    raw = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    reply = legacy.clean_ai_reply(raw)
                    result = f"{reply}\n\n[知识库：当前 Bridge 版本未挂载测试上下文]\n[模型：{model}]"
            except Exception as exc:
                result = f"❌ 请求大模型出错：{exc}"
            self.sandboxFinished.emit(result)

        threading.Thread(target=worker, daemon=True).start()
        return "⏳ 测试请求已发送，等待模型返回。"


class VueControlCenter(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setWindowTitle("微信 AI 自动回复 · Vue 控制中心")
        self.resize(1280, 820)
        self.setMinimumSize(1040, 700)
        icon_path = legacy.WeChatBotGUI._resolve_icon_path()
        if icon_path:
            self.setWindowIcon(QIcon(icon_path))
        self._tray_icon = QSystemTrayIcon(self.windowIcon(), self)
        self._tray_icon.setToolTip("微信 AI 自动回复")
        tray_menu = QMenu(self)
        show_action = tray_menu.addAction("打开控制中心")
        show_action.triggered.connect(self._show_from_tray)
        tray_menu.addSeparator()
        close_action = tray_menu.addAction("退出")
        close_action.triggered.connect(self.close)
        self._tray_icon.setContextMenu(tray_menu)
        self._tray_icon.activated.connect(self._on_tray_activated)
        self._tray_icon.show()

        self._frontend_server = _FrontendServer(FRONTEND_DIR)
        self.bridge = AppBridge(self)
        self.channel = QWebChannel(self)
        self.channel.registerObject("appBridge", self.bridge)
        self.view = QWebEngineView(self)
        self.view.page().setWebChannel(self.channel)
        self.setCentralWidget(self.view)
        index_path = os.path.join(FRONTEND_DIR, "index.html")
        if not os.path.exists(index_path):
            raise FileNotFoundError(f"未找到 Vue 构建产物：{index_path}，请先执行 npm run build")
        qwebchannel_path = os.path.join(FRONTEND_DIR, "qwebchannel.js")
        if not os.path.exists(qwebchannel_path):
            qrc = QFile(":/qtwebchannel/qwebchannel.js")
            if qrc.open(QIODevice.ReadOnly):
                with open(qwebchannel_path, "wb") as handle:
                    handle.write(bytes(qrc.readAll()))
                qrc.close()
        index_url = QUrl(self._frontend_server.url)
        self.view.setUrl(index_url)

    def _show_from_tray(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._show_from_tray()

    def closeEvent(self, event) -> None:
        try:
            self.bridge._gui.is_monitoring = False
            self.bridge._gui.close()
        except Exception:
            pass
        self._tray_icon.hide()
        super().closeEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
    window = VueControlCenter()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
