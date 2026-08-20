# lmstudio-zh-cn

LM Studio 界面汉化脚本（简体中文）

将 LM Studio 界面中硬编码的英文文本改写为简体中文。LM Studio 自带 i18n 中文语言包（在设置中把语言切换为简体中文即可启用），但顶栏导航、设置界面、聊天输入框等大量文本是硬编码英文、不随语言切换，本脚本通过改写打包后的 `main_window.js` 完成界面汉化。

> ⚠️ **翻译说明**：本项目的中文翻译由 **AI 自动生成**（非官方翻译）。术语可能不够精确，请以实际使用为准。如有更好的译法，欢迎提交 PR 或 Issue。

## 功能

- 自动探测 LM Studio 安装目录（注册表 / 常见路径 / 运行中进程）
- 自动备份原文件为 `main_window.js.bak`（仅首次）
- 覆盖顶栏导航、聊天界面、设置界面、模型参数面板、通用按钮等 160+ 处硬编码英文文本
- 幂等安全：重复运行不会破坏已汉化的文件
- 支持一键恢复原文件

## 使用方法

### 环境要求

- Python 3.8+
- LM Studio 已安装（Windows）

### 汉化

```bash
# 自动探测安装目录并汉化
python lmstudio-zh-cn.py

# 指定 LM Studio 安装目录
python lmstudio-zh-cn.py --path "F:\llm\LM Studio"
```

脚本会提示你**先完全退出 LM Studio**，再执行汉化。

### 恢复原文件

```bash
python lmstudio-zh-cn.py --restore
```

### 其他参数

```bash
python lmstudio-zh-cn.py --help     # 查看所有参数
python lmstudio-zh-cn.py --check    # 检查当前文件汉化状态（不修改）
```

## 注意事项

1. 汉化前请先**完全退出 LM Studio**，否则文件可能被占用或修改无效。
2. 原文件会自动备份为 `resources\app\.webpack\renderer\main_window.js.bak`。
3. **LM Studio 自动更新会覆盖 `main_window.js`**，更新后重新运行本脚本即可重新汉化。
4. 汉化后建议用 `node --check` 验证语法（可选）：
   ```bash
   node --check "F:\llm\LM Studio\resources\app\.webpack\renderer\main_window.js"
   ```
5. 本脚本直接修改 LM Studio 安装目录下的打包文件，属于**非官方修改**，可能不被 LM Studio 官方支持。使用风险自负。

## 免责声明

本项目仅用于个人学习与使用，与 LM Studio 及其开发方（Element Labs Inc）无任何关联。请遵守 LM Studio 的许可协议与当地法律法规。

## License

[MIT](LICENSE)
