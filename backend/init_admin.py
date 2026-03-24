#!/usr/bin/env python
"""
快速初始化脚本：创建超级管理员账号
使用方法：python init_admin.py
"""
import os
import sys
import django

# 设置 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(__file__))

django.setup()

from django.contrib.auth import get_user_model
from apps.products.models import Product

User = get_user_model()

def create_superuser():
    """创建超级管理员账号"""
    username = 'admin'
    password = 'admin123456'
    email = 'admin@silkroad.com'
    
    # 检查是否已存在
    if User.objects.filter(username=username).exists():
        print(f'✓ 超级管理员账号 "{username}" 已存在')
        user = User.objects.get(username=username)
    else:
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            role='admin'
        )
        print(f'✓ 已创建超级管理员账号')
    
    print(f'  用户名: {username}')
    print(f'  密码: {password}')
    print(f'  邮箱: {email}')
    print(f'  权限: is_staff={user.is_staff}, is_superuser={user.is_superuser}')
    return user

def create_sample_products():
    """创建示例产品"""
    products = [
        {
            'name': '阿克苏冰糖心苹果',
            'category': '水果',
            'region': '阿克苏',
            'current_price': 8.5,
            'stock': 1000,
            'unit': 'kg',
            'description': '新疆阿克苏冰糖心苹果，甜度高达16°'
        },
        {
            'name': '库尔勒香梨',
            'category': '水果',
            'region': '巴州',
            'current_price': 12.0,
            'stock': 800,
            'unit': 'kg',
            'description': '国家地理标志产品，皮薄汁多'
        },
        {
            'name': '吐鲁番葡萄',
            'category': '水果',
            'region': '吐鲁番',
            'current_price': 6.8,
            'stock': 1200,
            'unit': 'kg',
            'description': '无核白葡萄，享誉海内外'
        },
        {
            'name': '哈密瓜',
            'category': '水果',
            'region': '哈密',
            'current_price': 4.5,
            'stock': 500,
            'unit': 'kg',
            'description': '甜度高、口感好的代表'
        },
    ]
    
    count = 0
    for p in products:
        if not Product.objects.filter(name=p['name']).exists():
            Product.objects.create(**p, is_active=True)
            count += 1
    
    if count > 0:
        print(f'✓ 已创建 {count} 个示例产品')
    else:
        print(f'✓ 示例产品已存在')

if __name__ == '__main__':
    print('=' * 50)
    print('丝路农链 - 初始化脚本')
    print('=' * 50)
    
    # 创建数据库表
    print('\n[1/3] 创建数据库表...')
    os.system('python manage.py migrate')
    
    # 创建超级管理员
    print('\n[2/3] 创建超级管理员账号...')
    create_superuser()
    
    # 创建示例产品
    print('\n[3/3] 创建示例产品...')
    create_sample_products()
    
    print('\n' + '=' * 50)
    print('✓ 初始化完成！')
    print('=' * 50)
    print('\n现在可以启动后端服务：')
    print('  python manage.py runserver')
    print('\n然后在前端登录：')
    print('  用户名: admin')
    print('  密码: admin123456')
