import json
import os
import requests
import pdfplumber
from docx import Document
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()
API_KEY = os.getenv("DS_API_KEY")
API_BASE_URL = os.getenv("DS_API_BASE_URL", "https://api.moonshot.cn/v1")
AI_MODEL = os.getenv("DS_MODEL", "moonshot-v1-8k")

# print("API_KEY:", API_KEY)
# print("API_BASE_URL:", API_BASE_URL)
# print("AI_MODEL:", AI_MODEL)


# 提取文本内容
def extract_text(file_path):
    if not os.path.exists(file_path):
        return ""

    text = ""
    if file_path.endswith('.pdf'):
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
    elif file_path.endswith('.docx'):
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    elif file_path.endswith('.txt'):
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
    else:
        raise ValueError("不支持的文件格式")

    return text[:10000]  # 限制文本长度


# 调用 Kimi API
def call_kimi_api(messages, temperature=0.0, max_tokens=4000):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }

    payload = {
        "model": AI_MODEL,
        "messages": messages,
        "temperature": temperature,
    }

    try:
        response = requests.post(
            f"{API_BASE_URL}/chat/completions",
            headers=headers,
            json=payload
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"API调用失败: {e}")
        return None


# 生成测试用例
def generate_test_cases(file_path,user_messages):
    """
    生成测试用例，支持文件输入或直接传入对话消息

    参数:
    file_path (str): 需求文档文件路径
    user_messages (list): 用户消息列表，格式为 [{"role": "user", "content": "..."}]

    返回:
    tuple: (测试用例列表, 更新后的完整对话历史)
    """

    messages = []
    # 初始化系统角色
    messages.append({"role": "system", "content": "你是一个专业的测试工程师"})

    # 提取文本内容
    if file_path is None:
        raise ValueError("请提供文件路径")
    content = extract_text(file_path)

    # 构造提示词
    prompt = f"""
    请根据以下需求文档内容{content}
    并结合用户要求{user_messages}生成测试用例：

    要求：
    1. 测试用例包含以下字段：模块、测试点、前置操作、测试步骤、预计结果、用例优先级（高/中/低），并按照高中低优先级排序
    2. 测试步骤用序号列表表示
    3. 至少生成10个测试用例，覆盖不同模块
    4、按照功能测试、兼容测试、接口测试、边界值测试、安全测试等分类进行区分（不局限于这几个分类）
    4. 输出格式为JSON列表，每个元素为一个测试用例，严格遵循json结构规范
    5、若涉及到通用测试数据的，如：数值边界值/xss/sql脚本等，需要在步骤中给出具体的测试数据/脚本/工具。

    返回格式示例：
    [
        {{
            "type": "功能测试",
            "test_cases": [
                {{
                    "module": "登录模块",
                    "test_point": "正常登录流程",
                    "precondition": "已注册的有效用户账号",
                    "steps": [
                        "1. 访问系统登录页面",
                        "2. 输入有效用户名",
                        "3. 输入正确密码",
                        "4. 点击登录按钮"
                    ],
                    "expected_result": "成功跳转到用户仪表盘页面",
                    "priority": "高"
                }},
                // 更多测试用例...
            ]
        }},
        {{
            "type": "兼容测试",
            "test_cases": [
                {{
                    "module": "UI渲染",
                    "test_point": "Chrome浏览器兼容性",
                    "precondition": "安装Chrome v115+",
                    "steps": [
                        "1. 在Chrome中打开应用首页",
                        "2. 浏览各主要功能页面",
                        "3. 执行核心操作流程"
                    ],
                    "expected_result": "所有元素正常渲染，功能可用",
                    "priority": "中"
                }},
            ]
        }},
        // 更多测试分类...

    ]
    """

    # 准备API请求
    messages.append({"role": "user", "content": prompt})

    # 调用Kimi API
    response = call_kimi_api(messages, temperature=0.5, max_tokens=2000)
    if not response:
        return []

    # 获取响应内容
    result = response['choices'][0]['message']['content'].strip()

    # 解析返回的JSON
    try:
        # 确保只提取JSON部分
        if result.startswith('```json'):
            result = result[7:-3]  # 移除代码块标记
        test_cases = json.loads(result)
        return test_cases
    except (json.JSONDecodeError, KeyError) as e:
        print(f"JSON解析错误: {e}")
        return []


# 处理用户消息
def process_user_message(message, file_path, history=None):
    # 初始化消息历史
    if history is None:
        history = [
            {"role": "system", "content": "你是一个测试工程师助手，帮助用户根据需求文档生成测试用例。"}
        ]

    # 添加文件内容（如果有）
    if file_path and os.path.exists(file_path):
        content = extract_text(file_path)
        history.append({
            "role": "system",
            "content": f"当前需求文档内容摘要：{content[:2000]}"
        })

    # 添加用户消息
    history.append({"role": "user", "content": message})

    # 调用Kimi API
    response = call_kimi_api(history, temperature=0.7, max_tokens=1000)
    if not response:
        return {
            "reply": "API调用失败，请稍后重试",
            "test_cases": [],
            "history": history
        }

    # 获取AI回复
    ai_reply = response['choices'][0]['message']['content'].strip()

    # 添加到历史记录
    history.append({"role": "assistant", "content": ai_reply})

    # 检查回复中是否包含测试用例
    test_cases = []
    if "测试用例" in ai_reply and "[" in ai_reply and "]" in ai_reply:
        try:
            # 尝试提取JSON格式的测试用例
            start_idx = ai_reply.index('[')
            end_idx = ai_reply.rindex(']') + 1
            json_str = ai_reply[start_idx:end_idx]
            test_cases = json.loads(json_str)
        except (ValueError, json.JSONDecodeError) as e:
            print(f"测试用例解析错误: {e}")

    return {
        "reply": ai_reply,
        "test_cases": test_cases,
        "history": history
    }


def generate_code_prompts_ai(json_data):
    """
    调用AI，根据用户输入的json_data生成结构化的前后端代码提示词，输出为JSON对象，便于解析和渲染。
    """
    try:
        data = json.loads(json_data)
        project_design = data.get('project_design', '')
        requirements = data.get('requirements', '')
        json_schema = data.get('json_schema', '')
        frontend_framework = data.get('framework', {}).get('frontend', 'layui')
        backend_framework = data.get('framework', {}).get('backend', 'django-monolithic')
    except Exception:
        frontend_framework = 'layui'
        backend_framework = 'django-monolithic'
        project_design = ''
        requirements = ''
        json_schema = ''

    user_prompt = f'''{{
        "frontend_prompt": "请基于 {frontend_framework} 框架开发商品管理系统前端页面，要求继承 base.html 基类模板，在 项目根目录的templates 中实现页面，实现以下功能...\n页面代码必须符合Django templates规范，包含{{% extends 'base.html' %}}、{{% block content %}}、{{% block extra_js %}}等必要字段（如有需要）",
        "backend_prompt": "请基于 {backend_framework},实现后端逻辑，要求:\n1、在 page app 中实现页面路由，仅渲染页面，不处理数据\n2、在 api app 中实现商品数据接口，仅处理数据，不渲染页面\n..."
    }}'''
    system_prompt = (
        f"你是一个资深的全栈开发专家，擅长根据用户功能需求{requirements}，数据结构{json_schema}，并结合项目框架设计{project_design}，生成前后端实现方案的提示词。"
        "请严格按照如下格式输出：\n"
        "输出一个JSON对象，包含 frontend_prompt 和 backend_prompt 两个字段，分别为详细的结构化提示词内容。\n"
        "所有输出内容必须分段换行（如用\\n或直接换行），每个要点单独一行，便于阅读。"
        "涉及有序/无序列表时，使用标准markdown格式（如1. 2. 或- *），每级缩进2-4空格。"
        "只需给出详细的实现思路和结构化提示词，无需输出完整代码。"
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    response = call_kimi_api(messages, temperature=0.5, max_tokens=1200)
    if not response:
        return {"frontend_prompt": "AI接口调用失败", "backend_prompt": "AI接口调用失败"}
    ai_reply = response['choices'][0]['message']['content'].strip()
    # 解析AI返回的JSON对象
    try:
        if ai_reply.startswith('```json'):
            ai_reply = ai_reply[7:-3].strip()
        result = json.loads(ai_reply)
        frontend_prompt = result.get('frontend_prompt', '')
        backend_prompt = result.get('backend_prompt', '')
    except Exception as e:
        frontend_prompt = backend_prompt = f'AI输出解析失败: {str(e)}\n原始内容：\n{ai_reply}'
    return {
        "frontend_prompt": frontend_prompt,
        "backend_prompt": backend_prompt
    }


def generate_code_files_ai(json_data, prompts):
    """
    调用AI，根据提示词生成前后端代码文件，返回文件名、路径、代码内容。
    支持AI返回格式为：
    1. 标准JSON数组（推荐）
    2. 多个文件名+路径+代码块的纯文本（如 xxx.py\napi/xxx.py\n代码...\nxxx.html\ntemplates/xxx.html\n代码...）
    3. 多个文件名+代码块的纯文本（如 xxx.py\n代码...\nxxx.html\n代码...）
    """
    import re
    try:
        data = json.loads(json_data)
    except Exception:
        data = {}
    frontend_prompt = prompts.get('frontend_prompt', '')
    backend_prompt = prompts.get('backend_prompt', '')
    # 提取项目框架设计
    project_design = data.get('project_design', {})
    project_design_str = ''
    if isinstance(project_design, dict):
        project_design_str = '\n'.join([f"{k}: {v}" for k, v in project_design.items()])
    elif isinstance(project_design, str):
        project_design_str = project_design
    # 组织AI指令
    system_prompt = (
        "你是一个资深的全栈开发专家，擅长根据详细提示词生成高质量的前端和后端代码。"
        "请严格按照如下要求输出：\n"
        "1. base.html 已经存在，无需生成。\n"
        "2. 页面渲染相关路由代码文件请放在 page app 下，接口处理相关代码（如 views.py, models.py, serializers.py 等）请放在 api app 下，路径需符合 Django 项目结构。\n"
        "3. 新生成的xxx.html页面放在templates目录下; js、css资源放在static目录下的css、js文件夹，使用时被引用\n"
        f"4. 项目框架设计如下（请严格遵循）：\n{project_design_str}\n"
        "5. 输出格式必须为JSON数组，每个元素包含 filename, filepath, code 三个字段。例如：\n[\n  {\"filename\": \"xxx.py\", \"filepath\": \"api/\", \"code\": \"...\"},\n  {\"filename\": \"xxx.html\", \"filepath\": \"templates/\", \"code\": \"...\"}\n]。不要输出多余解释。"
    )
    user_prompt = (
        f"请根据以下前端和后端提示词，分别生成对应的代码文件：\n\n【前端提示词】：\n{frontend_prompt}\n\n【后端提示词】：\n{backend_prompt}\n\n要求：\n1. base.html 已有，无需生成。\n2. 页面渲染相关代码文件请放在 page app 下，接口处理相关代码请放在 api app 下，路径需符合 Django 项目结构。\n3. 项目框架设计如下（请严格遵循）：\n{project_design_str}\n4. 输出格式必须为JSON数组，每个元素包含 filename, filepath, code 三个字段。例如：\n[\n  {{\"filename\": \"xxx.py\", \"filepath\": \"api/\", \"code\": \"...\"}},\n  {{\"filename\": \"xxx.html\", \"filepath\": \"templates/\", \"code\": \"...\"}}\n]。不要输出多余解释。"
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    response = call_kimi_api(messages, temperature=0.5, max_tokens=4000)
    if not response:
        return []
    ai_reply = response['choices'][0]['message']['content'].strip()
    # 优先尝试JSON解析
    try:
        if ai_reply.startswith('```json'):
            ai_reply = ai_reply[7:-3].strip()
        result = json.loads(ai_reply)
        # result 应为 [{filename, filepath, code}, ...]
        if isinstance(result, list) and all(isinstance(f, dict) and 'filename' in f and 'code' in f for f in result):
            return result
    except Exception:
        pass
    # 尝试按文件名+路径+代码块格式解析
    files = []
    pattern = re.compile(r'^([\w\-.]+)\n([\w\-/\.]+)\n([\s\S]*?)(?=^[\w\-.]+\n[\w\-/\.]+\n|\Z)', re.MULTILINE)
    for match in pattern.finditer(ai_reply):
        filename = match.group(1).strip()
        filepath = match.group(2).strip()
        code = match.group(3).strip('\n')
        files.append({
            'filename': filename,
            'filepath': filepath,
            'code': code
        })
    if files:
        return files
    # 尝试按文件名+代码块格式解析
    files = []
    pattern2 = re.compile(r'^([\w\-.]+)\n([\s\S]*?)(?=^[\w\-.]+\n|\Z)', re.MULTILINE)
    for match in pattern2.finditer(ai_reply):
        filename = match.group(1).strip()
        code = match.group(2).strip('\n')
        files.append({
            'filename': filename,
            'filepath': '',
            'code': code
        })
    if files:
        return files
    # 兜底：返回原始内容
    return [{
        'filename': 'error.txt',
        'filepath': './',
        'code': f'AI输出解析失败，原始内容：\n{ai_reply}'
    }]