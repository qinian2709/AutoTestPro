import os
import json
import random
import uuid
from datetime import timedelta, datetime

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.core.cache import cache
from .ai_service import generate_test_cases, process_user_message, generate_code_prompts_ai, generate_code_files_ai


# 文件上传视图
@csrf_exempt
def upload_file(request):
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        # 生成唯一文件名
        file_ext = os.path.splitext(file.name)[1]
        file_name = f"{uuid.uuid4().hex}{file_ext}"

        # 保存文件
        file_path = os.path.join(settings.MEDIA_ROOT, file_name)
        with open(file_path, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)

        # 生成文件访问令牌 (1小时有效)
        file_token = uuid.uuid4().hex
        cache.set(
            key=file_token,
            value={
                'filename': file.name,
                'path': file_path
            },
            timeout=3600  # 1小时有效期
        )

        return JsonResponse({
            'code': 0,
            'msg': '上传成功',
            'data': {
                'filename': file.name,
                'path': file_path,
                'file_token': file_token  # 返回文件令牌给客户端
            }
        })
    return JsonResponse({'code': 1, 'msg': '请上传文件'}, status=400)


# 处理用户消息
@csrf_exempt
def chat(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')
            file_token = data.get('file_token', '')  # 从请求中获取文件令牌

            # 通过令牌获取文件信息
            file_info = cache.get(file_token) if file_token else None
            if not file_info:
                return JsonResponse({'code': 1, 'msg': '文件令牌无效或已过期'}, status=400)

            # 处理用户消息并获取AI回复
            result = process_user_message(user_message, file_info.get('path', ''))

            return JsonResponse({
                'code': 0,
                'data': {
                    'reply': result['reply'],
                    'test_cases': result.get('test_cases', [])
                }
            })
        except Exception as e:
            return JsonResponse({'code': 2, 'msg': f'处理错误: {str(e)}'}, status=500)
    return JsonResponse({'code': 1, 'msg': '无效请求'}, status=400)


# 生成测试用例
@csrf_exempt
def generate_testcases(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')
            file_token = data.get('file_token', '')  # 从请求中获取文件令牌

            # 通过令牌获取文件信息
            file_info = cache.get(file_token) if file_token else None
            if not file_info:
                return JsonResponse({'code': 1, 'msg': '文件令牌无效或已过期'}, status=400)

            # 生成测试用例
            test_cases = generate_test_cases(file_info['path'], user_message)
            if not test_cases:
                return JsonResponse({'code': 3, 'msg': '生成测试用例失败'}, status=400)

            return JsonResponse({
                'code': 0,
                'data': test_cases
            })
        except Exception as e:
            return JsonResponse({'code': 2, 'msg': f'生成测试用例错误: {str(e)}'}, status=500)
    return JsonResponse({'code': 1, 'msg': '无效请求'}, status=400)


# 生成前后端代码提示词
@csrf_exempt
def generate_code_prompts(request):
    """
    接收JSON数据结构和功能需求，调用AI生成前后端代码提示词
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            # 兼容前端projectDesign参数
            project_design = data.get('projectDesign') or data.get('项目框架设计')
            if project_design:
                data['项目框架设计'] = project_design
            json_data = json.dumps(data, ensure_ascii=False)
            result = generate_code_prompts_ai(json_data)
            frontend_prompt = result.get('frontend_prompt', '')
            backend_prompt = result.get('backend_prompt', '')
            return JsonResponse({
                'code': 0,
                'msg': 'success',
                'data': {
                    'frontend_prompt': frontend_prompt,
                    'backend_prompt': backend_prompt
                }
            })
        except Exception as e:
            return JsonResponse({'code': 1, 'msg': f'生成提示词失败: {str(e)}'}, status=500)
    return JsonResponse({'code': 1, 'msg': '仅支持POST请求'}, status=400)

@csrf_exempt
def generate_code_files(request):
    """
    接收json_data和prompts，调用AI生成代码文件
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            # 兼容前端projectDesign参数
            json_data_obj = data.get('json_data', {})
            project_design = data.get('projectDesign') or json_data_obj.get('项目框架设计')
            if project_design:
                json_data_obj['项目框架设计'] = project_design
            json_data = json.dumps(json_data_obj, ensure_ascii=False)
            prompts = data.get('prompts', {})
            code_files = generate_code_files_ai(json_data, prompts)
            return JsonResponse({
                'code': 0,
                'msg': 'success',
                'data': {
                    'code_files': code_files
                }
            })
        except Exception as e:
            return JsonResponse({'code': 1, 'msg': f'生成代码失败: {str(e)}'}, status=500)
    return JsonResponse({'code': 1, 'msg': '仅支持POST请求'}, status=400)


def user_data_api(request):
    """用户数据API"""
    users = [
        {'id': 1, 'name': 'Alice', 'email': 'alice@example.com', 'status': 'active'},
        {'id': 2, 'name': 'Bob', 'email': 'bob@example.com', 'status': 'inactive'},
        {'id': 3, 'name': 'Charlie', 'email': 'charlie@example.com', 'status': 'active'}
    ]
    return JsonResponse({'users': users})


def stats_api(request):
    """统计信息API"""
    stats = {
        'visitors': random.randint(1000, 5000),
        'sales': random.randint(50, 200),
        'conversion_rate': round(random.uniform(2.5, 15.0), 1),
        'revenue': round(random.uniform(5000, 25000), 2)
    }
    return JsonResponse(stats)


def activity_api(request):
    """活动日志API"""
    activities = []
    actions = ['登录', '购买', '评论', '分享', '浏览']
    for i in range(5):
        activities.append({
            'id': i + 1,
            'user': f'用户{random.randint(100, 999)}',
            'action': random.choice(actions),
            'time': (datetime.now() - timedelta(minutes=random.randint(1, 120))).strftime("%H:%M")
        })
    return JsonResponse({'activities': activities})

def product_list(request):
    # 获取商品列表，返回假数据
    return JsonResponse({
        'code': 0,
        'msg': 'success',
        'count': 3,
        'data': [
            {'id': 1, 'name': '商品1', 'price': 100, 'stock': 100, 'status': 1, 'create_time': '2021-01-01 12:00:00'},
            {'id': 2, 'name': '商品2', 'price': 200, 'stock': 200, 'status': 0, 'create_time': '2021-01-02 12:00:00'},
            {'id': 3, 'name': '商品3', 'price': 300, 'stock': 300, 'status': 1, 'create_time': '2021-01-03 12:00:00'}
        ]
    })