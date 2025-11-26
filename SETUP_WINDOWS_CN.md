# BYPMS数据仪表板 - Windows安装指南

本指南将帮助您在Windows笔记本电脑上设置和运行BYPMS数据仪表板，即使您不是开发人员也能轻松操作。

## 准备工作

您需要在Windows机器上安装Python和代码编辑器。

## 步骤1：安装Python

1. **下载Python：**
   - 访问 https://www.python.org/downloads/
   - 点击"Download Python 3.x.x"（最新版本）
   - **重要：** 安装过程中务必勾选"Add Python to PATH"

2. **验证安装：**
   - 按`Windows键 + R`，输入`cmd`，按回车
   - 输入`python --version`并按回车
   - 您应该看到类似"Python 3.x.x"的信息

## 步骤2：下载应用程序

1. **获取应用文件：**
   - 将所有应用文件下载到一个文件夹（例如：`C:\bypms-dashboard\`）
   - 确保您有以下文件：
     - `app.py`
     - `requirements.txt`
     - `templates\index.html`
     - `.env.example`

## 步骤3：设置环境

1. **打开命令提示符：**
   - 按`Windows键 + R`，输入`cmd`，按回车
   - 导航到您的应用文件夹：`cd C:\bypms-dashboard`

2. **创建虚拟环境：**
   ```cmd
   python -m venv venv
   ```

3. **激活虚拟环境：**
   ```cmd
   venv\Scripts\activate
   ```
   您应该在命令行开头看到`(venv)`。

4. **安装依赖项：**
   ```cmd
   pip install -r requirements.txt
   ```

## 步骤4：配置您的凭据

1. **复制示例文件：**
   - 复制`.env.example`文件并重命名为`.env`

2. **获取您的Cookie：**
   - 打开Google Chrome或Edge浏览器
   - 访问 https://www.bypms.cn 并登录
   - 按`F12`打开开发者工具
   - 转到"Network（网络）"选项卡
   - 刷新页面或点击页面
   - 找到任意请求，在请求头中查找"Cookie"
   - 复制整个cookie值

3. **更新.env文件：**
   - 用记事本打开`.env`文件
   - 将`your_cookie_value_here`替换为您的实际cookie值
   - 保存文件

## 步骤5：运行应用程序

1. **启动应用：**
   ```cmd
   python app.py
   ```

2. **访问仪表板：**
   - 打开您的网络浏览器
   - 访问：http://localhost:8000
   - 您应该能看到BYPMS数据仪表板

## 步骤6：配置自动获取时间（可选）

如果您想更改应用自动获取数据的时间：

1. **用记事本打开app.py**
2. **找到这一行：**
   ```python
   SCHEDULED_MINUTE = 21  # 配置每小时自动获取的分钟数 (0-59)
   ```
3. **更改数字（0-59）：**
   - `SCHEDULED_MINUTE = 15` → 每小时XX:15分获取数据
   - `SCHEDULED_MINUTE = 30` → 每小时XX:30分获取数据
4. **保存文件并重启应用**

## 日常使用

### 启动应用：
1. 打开命令提示符
2. 导航到您的文件夹：`cd C:\bypms-dashboard`
3. 激活环境：`venv\Scripts\activate`
4. 启动应用：`python app.py`
5. 打开浏览器：http://localhost:8000

### 停止应用：
- 在命令提示符中按`Ctrl + C`

## 故障排除

### "Python is not recognized（无法识别Python）"
- 重新安装Python并确保勾选"Add Python to PATH"

### "No module named Flask（找不到Flask模块）"
- 确保您激活了虚拟环境：`venv\Scripts\activate`
- 尝试重新安装：`pip install -r requirements.txt`

### "Cookie not found（找不到Cookie）"错误
- 检查您的`.env`文件是否存在（不是`.env.example`）
- 确保您的cookie是最新的（从浏览器获取新的cookie）

### 数据无法加载
- 检查您的网络连接
- 验证您的bypms.cn账户是否正常工作
- 查看命令提示符中的错误信息

### 端口8000已被占用
- 关闭其他使用8000端口的应用程序
- 或在`app.py`中更改端口（最后一行）：`app.run(debug=True, host='0.0.0.0', port=5000)`

## 功能特性

- **自动数据获取：** 应用程序在配置的分钟数自动获取新数据（默认：每小时XX:21分）
- **手动刷新：** 随时点击"刷新数据"按钮进行即时更新
- **自动刷新显示：** 当计划数据到达时，网页自动更新
- **数据历史：** 所有历史数据保存在`data.json`中，应用重启后数据仍然保留
- **每日汇总：** 应用自动计算并显示每日汇总总计

## 文件位置

- **数据存储：** `data.json`（包含所有历史数据）
- **配置：** `.env`（包含您的cookie凭据）
- **日志：** 查看命令提示符窗口中的状态信息

## 安全注意事项

- 保持您的`.env`文件私密（包含您的登录凭据）
- 不要与他人分享您的cookie值
- 如果您的bypms.cn密码更改，您需要获取新的cookie

## 获取帮助

如果遇到问题：
1. 查看命令提示符中的错误信息
2. 验证您的`.env`文件包含正确的cookie
3. 确保您可以在浏览器中登录bypms.cn
4. 尝试从浏览器获取新的cookie