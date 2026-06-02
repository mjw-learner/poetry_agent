# 古诗词解析与创作Agent

一个用 Flask + Dashscope（阿里云通义）实现的示例应用，支持：

- 输入古诗，解析意象、典故、情感、白话译文与格律；
- 根据主题与格律生成符合要求的古诗词；

注意：此项目不包含私钥，需在项目根创建 `.env` 并设置 `DASHSCOPE_API_KEY`。

快速开始：

1. 创建并激活 Python 虚拟环境（Windows PowerShell）：

```powershell
python -m venv .venv; ; .\.venv\Scripts\Activate.ps1
```

2. 安装依赖：

```powershell
pip install -r requirements.txt
```

3. 在项目根创建 `.env`：

```
DASHSCOPE_API_KEY=sk-你的密钥
```

4. 运行应用：

```powershell
python app.py
```

5. 在浏览器打开 http://127.0.0.1:8080

安全说明：不要将 `.env`、`node_modules`、`__pycache__` 等提交至版本控制。评审时会根据 `requirements.txt` 重新安装依赖。

---
项目结构（简要）：

- app.py - Flask 后端
- templates/index.html - 前端 HTML
- static/js/script.js - 前端 JS
- static/css/style.css - 样式
- requirements.txt - Python 依赖
- .env - 本地环境变量（含 API Key，不提交）

打包提交说明：
- 请不要将 `.env`、`.venv`、`node_modules`、`__pycache__` 等依赖或私密文件包含在压缩包中。
- 项目已包含 `.gitignore` 以忽略这些文件。
- 我们提供了一个打包脚本 `pack.sh`（在项目根），运行它会生成一个只包含源码和必要文件的 zip 包：

	./pack.sh

 生成的压缩包可用于代码审查或提交。
