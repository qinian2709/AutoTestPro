# 返回视图，templates下的case.html
from datetime import datetime, timedelta

from django.shortcuts import render


def case(request):
    return render(request, 'case.html')


def dashboard(request):
    """渲染控制面板页面"""
    context = {
        'title': '混合架构演示',
        'current_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    return render(request, 'dashboard.html', context)


def generate_code_prompts_page(request):
    """
    仅渲染生成前后端代码提示词页面，不处理表单提交和AI逻辑
    """
    return render(request, 'generate_code_prompts.html')


def render_product_list(request):
    return render(request, 'product_list.html')


def render_money(request):
    return render(request, 'money.html')