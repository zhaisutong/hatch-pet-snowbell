# Snowbell Windows Desktop Pet

Snowbell 是一个轻量的 Windows 桌面宠物应用。它使用 PyQt5 构建，包含深色科技风控制台和透明置顶的桌宠窗口。

这是项目的第一版开源发布，后续会继续升级交互、状态和打包体验。

## 功能

- 深色控制台：启动、隐藏、挥手、状态切换。
- 透明桌宠窗口：支持拖拽、缩放、透明度调整。
- 9 种动画状态：`idle`、`waiting`、`running`、`running-right`、`running-left`、`jumping`、`waving`、`review`、`failed`。
- 输入感知：检测输入焦点、键盘输入和中文输入法状态。
- 工作日提醒：午餐提醒、下班追随鼠标。
- PyInstaller 打包：生成 Windows 可运行目录。

## 快速开始

```powershell
pip install -r requirements.txt
python snowbell_app.py
```

## 其他入口

```powershell
python desktop_pet_ime.py      # 只启动增强版桌宠
python preview_actions.py      # 查看所有动作预览
python debug_focus.py          # 调试输入焦点检测
```

## 打包 Windows 应用

```powershell
.\build_windows.ps1
```

打包完成后，程序位于：

```text
dist\Snowbell\Snowbell.exe
```

建议将二进制压缩包上传到 GitHub Releases，不要提交到源码仓库。

## 项目结构

```text
.
├── snowbell_app.py          # 控制台应用入口
├── desktop_pet_ime.py       # 增强版桌宠逻辑
├── desktop_pet.py           # 基础版桌宠
├── preview_actions.py       # 动作预览工具
├── debug_focus.py           # 输入焦点调试工具
├── pet_request.json         # 动画状态和雪碧图配置
├── final/                   # 运行所需资源
├── qa/                      # 开发校验和预览资源
├── build_windows.ps1        # Windows 打包脚本
└── requirements.txt
```

## 资源说明

- `final/spritesheet.webp` 是 Snowbell 的最终 RGBA 雪碧图。
- `final/check.svg` 是控制台 UI 使用的勾选图标。
- `pet_request.json` 定义动作表、帧数和雪碧图布局。
- `qa/` 中的文件用于检查动画质量，不参与默认打包。

## 版本

当前版本：`v0.1.0`

## License

MIT License. See [LICENSE](LICENSE).
