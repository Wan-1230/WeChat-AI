# Vue 3 控制中心

这是微信 AI 自动回复项目的新一代桌面前端实验实现。

## 架构

- Vue 3 + TypeScript + Vite 负责界面、状态和动画
- Pinia 负责前端状态
- `@vueuse/motion` 负责声明式进入、位移和交互动效
- PySide6 `QWebEngineView` 承载构建后的 Vue 应用
- Qt WebChannel 将 Python 本地能力暴露给前端
- 现有 `wechat_ai_bot_dev.py`、Win32、OCR、知识库和配置文件继续复用

## 本地开发

```powershell
cd D:\Codex\WeChat-AI-Vue\frontend
npm install
npm run dev
```

浏览器开发模式会自动使用演示状态。桌面宿主加载生产构建产物。

```powershell
npm run build
cd ..
& D:\Codex\WeChat-AI-AutoReply\.venv\Scripts\python.exe .\vue_control_center.py
```

## 页面

- 控制台，连接状态、后台守护、运行轨迹和快捷动作
- AI 引擎，模型连接、回复行为和多模态开关
- 人设词，全局人设和好友专属人设编辑
- 防火墙，白名单、黑名单和策略开关
- 知识库，本地文档索引和检索入口
- 测试沙盒，脱离真实微信验证模型回复

## 视觉实现

- 采用深色品牌侧栏、浅色工作区和统一窗口壳层，顶栏与内容区共享同一套边界、间距和层级
- 使用参考项目中的本地 `OpenAI Sans` 与 `Noto Sans SC` 字体资源，不依赖在线字体服务
- 动效集中在页面进入、侧栏收起、按钮悬停和状态切换，减少大面积发光、粒子和营销式装饰
- Vue Bits 组件保留在本地源码中，仅使用适合桌面工作台的交互组件

## 桌面窗口与图标

- Vue 控制中心使用无边框 `QMainWindow`，页面顶栏承载拖动、双击最大化、最小化、最大化和关闭操作
- 窗口图标、任务栏图标、Windows 通知区域托盘图标和桌面快捷方式统一使用 `wechat_ai_auto_reply.ico`
- 新图标源图位于 `frontend/src/assets/wechat-ai-mark.png`
- PyInstaller 入口位于 `packaging/wechat_ai_auto_reply.spec`

旧版 PySide6 控制中心仍由 `wechat_bot_gui_dev.py` 保留，便于回退和对照验收。
