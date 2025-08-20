# AutoTestPro - 自动化测试平台

AutoTestPro是一个集成AI能力的自动化测试平台，旨在帮助测试团队提高测试效率，快速生成高质量测试用例，支持多种测试类型和文档格式。

## 功能特点

- **AI驱动的测试用例生成**：通过调用Kimi API，根据需求文档自动生成测试用例
- **多格式文档支持**：支持PDF、DOCX、TXT等格式的需求文档解析
- **多样化测试类型**：涵盖功能测试、兼容测试、接口测试、边界值测试、安全测试等
- **直观的用户界面**：提供控制面板、测试用例管理等可视化界面
- **文档上传与管理**：支持需求文档上传，并生成临时访问令牌
- **智能代码生成**：根据功能描述适配当前框架生成代码提示词以及代码文件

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
│   ├── ai_service.py     # AI服务集成与测试用例生成、代码生成
│   ├── views.py          # 接口处理（包括代码生成API）
│   ├── urls.py           # API路由配置
├── page/                 # 页面视图模块
│   ├── views.py          # 页面渲染（包括代码生成页面）
│   ├── urls.py           # 页面路由配置
├── templates/            # HTML模板
│   ├── base.html         # 基础模板
│   ├── home.html         # 首页
│   ├── generate_code_prompts.html  # 代码生成页面
│   └── product_list.html # 示例页面
├── static/               # 静态css、js资源
│   ├── css/
│   │   ├── prompts.css   # 代码生成页面样式
│   │   └── ...
│   └── js/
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

### 主要功能页面
- **首页**: http://127.0.0.1:8000/ - 项目概览和导航
- **测试用例生成**: http://127.0.0.1:8000/case/ - 上传文档生成测试用例
- **代码生成**: http://127.0.0.1:8000/generate-code-prompts/ - 生成前后端代码提示词和代码文件
- **控制面板**: http://127.0.0.1:8000/dashboard/ - 系统状态监控

## 使用指南

### 测试用例生成
1. **上传需求文档**：在测试用例页面上传PDF、DOCX或TXT格式的需求文档
2. **生成测试用例**：输入具体要求，点击"生成用例"按钮
3. **查看与管理**：在右侧面板查看生成的测试用例，支持通过对话进一步优化

### 代码生成功能
1. **访问代码生成页面**：访问 `/generate-code-prompts/` 页面
2. **输入功能需求**：描述需要实现的功能，如"分页表格展示商品列表"
3. **定义数据结构**：提供JSON格式的数据结构定义
4. **生成提示词**：点击"生成提示词"按钮，系统会生成详细的前后端实现提示词
5. **生成代码文件**：基于提示词进一步生成完整的代码文件，包括：
   - 前端页面模板（templates目录）
   - 后端视图文件（page和api app）
   - 路由配置
   - 静态资源文件

#### 代码生成特性
- **框架适配**：自动适配Django前后端不分离模式
- **项目结构遵循**：严格按照项目架构设计生成代码
- **模板继承**：新页面自动继承base.html模板
- **模块化设计**：页面渲染与数据处理分离（page app vs api app）
- **代码规范**：生成的代码符合Django最佳实践


