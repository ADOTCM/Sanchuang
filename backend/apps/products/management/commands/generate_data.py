from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.products.models import Product, PriceHistory
from apps.trades.models import TradeOrder
from apps.logistics.models import LogisticsRecord, LogisticsEvent
from datetime import date, timedelta, datetime
import random

User = get_user_model()


class Command(BaseCommand):
    """
    初始化演示数据的管理命令
    生成新疆8大产区的农产品、价格历史、交易订单和物流数据
    使用方式: python manage.py generate_data
    """
    help = '生成丝路农链平台演示数据'

    # 新疆8大产区
    REGIONS = ['阿克苏', '喀什', '和田', '伊犁', '吐鲁番', '哈密', '巴州', '塔城']

    # 产品列表
    PRODUCTS = [
        {'name': '阿克苏冰糖心苹果', 'category': 'fruit', 'region': '阿克苏', 'base_price': 8.5},
        {'name': '库尔勒香梨', 'category': 'fruit', 'region': '巴州', 'base_price': 12.0},
        {'name': '吐鲁番葡萄', 'category': 'fruit', 'region': '吐鲁番', 'base_price': 6.8},
        {'name': '哈密瓜', 'category': 'fruit', 'region': '哈密', 'base_price': 4.5},
        {'name': '若羌红枣', 'category': 'dryfruit', 'region': '巴州', 'base_price': 35.0},
        {'name': '和田核桃', 'category': 'dryfruit', 'region': '和田', 'base_price': 28.0},
        {'name': '伊犁薰衣草蜂蜜', 'category': 'dryfruit', 'region': '伊犁', 'base_price': 80.0},
        {'name': '喀什石榴', 'category': 'fruit', 'region': '喀什', 'base_price': 9.0},
    ]

    def handle(self, *args, **options):
        self.stdout.write('开始生成演示数据...')
        self._create_users()
        self._create_products()
        self._create_price_history()
        self._create_orders()
        self.stdout.write(self.style.SUCCESS('演示数据生成完成！'))

    def _create_users(self):
        """创建演示用户"""
        self.stdout.write('创建用户...')
        # 创建管理员
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@silkroad.com', 'admin123')
        # 创建合作社用户
        for i, region in enumerate(self.REGIONS):
            username = f'coop_{region}'
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(
                    username=username,
                    password='demo123456',
                    role='cooperative',
                    region=region,
                    company=f'{region}农业合作社'
                )
        # 创建采购商用户
        buyers = ['盒马鲜生', '沃尔玛', '永辉超市', '百果园', '京东生鲜']
        for buyer in buyers:
            username = f'buyer_{buyer}'
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(
                    username=username,
                    password='demo123456',
                    role='buyer',
                    company=buyer
                )
        self.stdout.write(f'  创建了 {User.objects.count()} 个用户')

    def _create_products(self):
        """创建农产品数据"""
        self.stdout.write('创建农产品...')
        for p in self.PRODUCTS:
            Product.objects.get_or_create(
                name=p['name'],
                defaults={
                    'category': p['category'],
                    'region': p['region'],
                    'current_price': p['base_price'],
                    'stock': random.randint(5000, 50000),
                    'unit': 'kg',
                    'description': f'来自{p["region"]}的优质{p["name"]}',
                    'is_active': True
                }
            )
        self.stdout.write(f'  创建了 {Product.objects.count()} 个产品')

    def _create_price_history(self):
        """生成30天历史价格数据"""
        self.stdout.write('生成价格历史数据...')
        products = Product.objects.all()
        today = date.today()
        count = 0
        for product in products:
            base_price = float(product.current_price)
            for days_ago in range(30, 0, -1):
                price_date = today - timedelta(days=days_ago)
                # 模拟价格波动
                fluctuation = random.uniform(-0.15, 0.15)
                price = base_price * (1 + fluctuation)
                price = round(max(0.1, price), 2)
                PriceHistory.objects.get_or_create(
                    product=product,
                    date=price_date,
                    defaults={
                        'price': price,
                        'volume': random.randint(500, 5000),
                        'source': 'market'
                    }
                )
                count += 1
        self.stdout.write(f'  生成了 {count} 条价格记录')

    def _create_orders(self):
        """创建模拟交易订单"""
        self.stdout.write('创建交易订单...')
        cooperatives = User.objects.filter(role='cooperative')
        buyers = User.objects.filter(role='buyer')
        products = Product.objects.all()
        statuses = ['pending', 'confirmed', 'shipping', 'completed']
        count = 0
        for _ in range(20):
            if not cooperatives.exists() or not buyers.exists():
                break
            seller = random.choice(cooperatives)
            buyer = random.choice(buyers)
            product = random.choice(products)
            quantity = random.randint(500, 10000)
            price = float(product.current_price) * random.uniform(0.9, 1.1)
            order = TradeOrder.objects.create(
                buyer=buyer,
                seller=seller,
                product=product,
                quantity=quantity,
                price=round(price, 2),
                total_amount=round(quantity * price, 2),
                status=random.choice(statuses)
            )
            # 为配送中和已完成订单创建物流记录
            if order.status in ['shipping', 'completed']:
                tracking = f'XJ{random.randint(100000, 999999)}'
                LogisticsRecord.objects.create(
                    order=order,
                    tracking_number=tracking,
                    origin=f'{seller.region}配送中心',
                    destination=f'{buyer.company}仓库',
                    status='in_transit' if order.status == 'shipping' else 'delivered',
                    current_location='兰州中转站'
                )
            count += 1
        self.stdout.write(f'  创建了 {count} 笔订单')
