# AutoTestPro - 自动化测试平台

AutoTestPro是一个集成AI能力的自动化测试平台，旨在帮助测试团队提高测试效率，快速生成高质量测试用例，支持多种测试类型和文档格式。

## 功能特点

- **AI驱动的测试用例生成**：通过调用Kimi API，根据需求文档自动生成测试用例
- **多格式文档支持**：支持PDF、DOCX、TXT等格式的需求文档解析
- **多样化测试类型**：涵盖功能测试、兼容测试、接口测试、边界值测试、安全测试等
- **直观的用户界面**：提供控制面板、测试用例管理等可视化界面
- **文档上传与管理**：支持需求文档上传，并生成临时访问令牌

## 技术栈

- **后端框架**：Django 4.2
- **前端框架**：Layui、Bootstrap Icons、Font Awesome
- **AI集成**：Moonshot API (Kimi)
- **文档处理**：pdfplumber、python-docx
- **其他依赖**：requests、python-dotenv、django-cors-headers

## 项目结构

```
AutoTestPro               # 项目根目录
├── AutoTestPro/          # 主项目目录
│   ├── views.py          # 主页面处理
│   ├── urls.py           # 主路由，映射到不同的子app
├── api/                  # API功能模块
│   ├── ai_service.py     # AI服务集成与测试用例生成
│   ├── views.py          # 接口
│   ├── urls.py           # API路由配置
├── page/                 # 页面视图模块
│   ├── views.py          # render页面
│   ├── urls.py           # 页面路由配置
├── templates/            # HTML模板
│   ├── base.html         # 基础模板
│   └── home.html         # 首页
├── static/               # 静态css、js资源
├── manage.py             # Django管理脚本
└── requirements.txt      # 项目依赖
```

## 快速开始


### 环境要求

- Python 3.11+
- pip (Python包管理工具)

### 安装步骤

1. 克隆项目代码库

```bash
git clone <repository-url>
cd AutoTestPro
```

2. 创建并激活虚拟环境

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

3. 安装依赖包

```bash
pip install -r requirements.txt
```

4. 配置环境变量

创建`.env`文件，添加以下内容：

```
MOONSHOT_API_KEY=your_api_key_here
```

5. 启动开发服务器

```bash
python manage.py runserver
```

6. 访问平台

打开浏览器，访问 http://127.0.0.1:8000

## 使用指南

1. **上传需求文档**：在测试用例页面上传PDF、DOCX或TXT格式的需求文档
2. **生成测试用例**：输入具体要求，点击"生成用例"按钮
3. **查看与管理**：在右侧面板查看生成的测试用例，支持通过对话进一步优化


