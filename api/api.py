from django.http import JsonResponse
from django.core.paginator import Paginator
import random
from datetime import datetime, timedelta

def product_list(request):
    # 生成模拟数据
    products = []
    for i in range(1, 101):
        products.append({
            'id': i,
            'product_name': f'商品{i}',
            'price': round(random.uniform(10.0, 1000.0), 2),
            'stock': random.randint(0, 500),
            'status': random.choice([0, 1]),
            'create_time': (datetime.now() - timedelta(days=random.randint(1, 365))).strftime('%Y-%m-%d %H:%M:%S'),
            'thumbnail': '/static/images/product_{}.png'.format(random.randint(1, 5))
        })
    
    # 分页处理
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 10))
    
    paginator = Paginator(products, limit)
    page_data = paginator.get_page(page)
    
    return JsonResponse({
        'code': 0, 
        'msg': 'success',
        'count': len(products),
        'data': list(page_data.object_list)
    })