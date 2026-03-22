# Zotera-X (PDF2ZH)

这是一款 Zotero 论文翻译插件（参考 zotero-pdf2zh 的实现方案设计），能够在 Zotero 界面中以右键触发的方式，将英文论文 PDF 翻译为高准确度的中文，并在保留原排版格式的基础上，进行中央对照显示。

## 目录结构

本插件由 **前端（Zotero JS 扩展）** 和 **后端（Python 翻译微服务）** 两部分组成：

- `plugin/`：这是需要打包成 `.xpi`（或是直接在 Zotero Developer 插件目录加载）的 Zotero 端代码。
- `backend/`：负责处理复杂排版解析、调用翻译模型（比如调用 DeepSeek 或各类兼容大模型）的后端引擎。

## 部署与使用测试

**第一步：运行翻译服务后台**
1. 确保安装了 Python 3.9+。
2. 打开终端，进入 `backend` 目录。
3. `pip install -r requirements.txt` (实际项目中还需配置 OCR 等高级包)。
4. `python server.py` 启动本地进程 (默认监听 `http://127.0.0.1:8888`)。

**第二步：安装 Zotero 插件**
1. 将 `plugin` 目录打包成一个 `.xpi` 压缩包（打包时，将文件全选后压缩为zip，最后改名为xpi）。
2. 在 Zotero (支持 Zotero 7 / 8) 主界面：`工具 -> 附加组件 -> Install Add-on From File`。
3. 选择 xpi 文件安装。

**第三步：一键翻译**
1. 在 Zotero 库中，选中想要翻译的含有 `.pdf` 附件的条目。
2. 右键单击论文，在弹出菜单底部选择 `🌐 Translate Paper to Chinese (Dual View)`。
3. Zotero 界面左下角会提示开始翻译，同时 Python 后台会接收任务。
4. 翻译完成后，Zotero 会自动在此条目下挂载一份 `-dual.pdf` 的翻译对照版文件，并内置打开。
