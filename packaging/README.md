# Windows 打包

先构建 Vue 前端，再使用项目环境中的 PyInstaller 生成带新图标的桌面程序。

```powershell
cd D:\Codex\WeChat-AI-Vue\frontend
npm run build

cd ..
pyinstaller packaging\wechat_ai_auto_reply.spec --noconfirm --clean
```

打包入口会使用根目录的 `wechat_ai_auto_reply.ico`，窗口、任务栏、桌面快捷方式和生成的 EXE 共用同一套图标资源。
