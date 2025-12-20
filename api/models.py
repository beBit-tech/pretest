from django.db import models
from django.db.models import Sum, F


class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name="商品名稱")
    price = models.PositiveIntegerField(verbose_name="商品價格")
    description = models.TextField(blank=True, verbose_name="商品描述")
    created_time = models.DateTimeField(auto_now_add=True, verbose_name="建立時間")

    class Meta:
        verbose_name = "商品"
        verbose_name_plural = "商品"
        ordering = ['-created_time']

    def __str__(self):
        return self.name


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', '待處理'),
        ('processing', '處理中'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
    ]

    order_number = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        verbose_name="訂單編號"
    )
    total_price = models.PositiveIntegerField(
        verbose_name="訂單總金額"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        db_index=True,
        verbose_name="訂單狀態"
    )
    customer_name = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="客戶姓名"
    )
    customer_email = models.EmailField(
        blank=True,
        verbose_name="客戶信箱"
    )
    products = models.ManyToManyField(
        Product,
        through='OrderItem',
        related_name='orders',
        verbose_name="商品"
    )
    created_time = models.DateTimeField(
        auto_now_add=True,
        verbose_name="建立時間"
    )
    updated_time = models.DateTimeField(
        auto_now=True,
        verbose_name="更新時間"
    )

    class Meta:
        verbose_name = "訂單"
        verbose_name_plural = "訂單"
        ordering = ['-created_time']

    def __str__(self):
        return self.order_number

    def calculate_total(self):
        result = self.items.aggregate(
            total=Sum(F('price_at_purchase') * F('quantity'))
        )
        return result['total'] or 0


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="訂單"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name="商品"
    )
    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name="數量"
    )
    price_at_purchase = models.PositiveIntegerField(
        verbose_name="購買時價格"
    )

    class Meta:
        verbose_name = "訂單項目"
        verbose_name_plural = "訂單項目"
        unique_together = [['order', 'product']]

    def __str__(self):
        return f"{self.order.order_number} - {self.product.name} x {self.quantity}"

    def get_subtotal(self):
        return self.price_at_purchase * self.quantity

