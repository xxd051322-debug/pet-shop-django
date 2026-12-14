from django.db import models
from django.db.models import Q
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from datetime import date
from django.core.exceptions import ValidationError

LOW_STOCK_THRESHOLD = 10  # 低库存阈值


def validate_not_future_date(value):
    if value > date.today():
        raise ValidationError("Дата заказа не может быть будущей")
    return value


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('корм', 'Корм для животных'),
        ('одежда', 'Одежда для животных'),
        ('лекарства', 'Лекарства для животных'),
        ('уход', 'Средства для ухода за шерстью'),
        ('игрушки', 'Игрушки для животных'),
    ]

    name = models.CharField(max_length=200, verbose_name="Название")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='корм', verbose_name="Категория")
    price = models.FloatField(verbose_name="Цена")
    stock = models.IntegerField(default=0, verbose_name="Остаток на складе")
    suitable_for = models.CharField(max_length=100, verbose_name="Для каких животных")
    expiration_date = models.DateField(null=True, blank=True, verbose_name="Срок годности")
    size = models.CharField(max_length=10, blank=True, default='', verbose_name="Размер")
    season = models.CharField(max_length=50, blank=True, default='', verbose_name="Сезон")
    color = models.CharField(max_length=50, blank=True, default='', verbose_name="Цвет")
    purpose = models.CharField(max_length=100, blank=True, default='', verbose_name="Назначение")
    effect = models.CharField(max_length=100, blank=True, default='', verbose_name="Эффект")
    sound = models.BooleanField(default=False, verbose_name="Издает звук")

    def __str__(self):
        return self.name

    @property
    def is_low_stock(self):
        return self.stock < LOW_STOCK_THRESHOLD

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"


class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', verbose_name="Пользователь")
    delivery_address = models.CharField(max_length=255, default='г. Владимир, ул. Ленина, 1', verbose_name="Адрес доставки")

    def __str__(self):
        return f"{self.user.username} - {self.delivery_address}"

    class Meta:
        verbose_name = "Профиль клиента"
        verbose_name_plural = "Профили клиентов"


class Order(models.Model):
    STATUS_CHOICES = [
        ('Новый', 'Новый'),
        ('Подтверждён', 'Подтверждён'),
        ('Собирается', 'Собирается'),
        ('Отправлен', 'Отправлен'),
        ('Выполнен', 'Выполнен'),
    ]

    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders', verbose_name="ID клиента")
    date = models.DateField(validators=[validate_not_future_date], default=date.today, verbose_name="Дата заказа")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Новый', verbose_name="Статус")
    total_sum = models.FloatField(verbose_name="Общая сумма")
    delivery_address = models.CharField(max_length=255, verbose_name="Адрес доставки")
    items = models.JSONField(default=list, verbose_name="Позиции (товары и количество)")

    def __str__(self):
        return f"Заказ {self.id} - {self.status}"

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ['-date', '-id']
        permissions = [
            ("can_search_order", "Может искать заказы"),
        ]


class StockMovement(models.Model):
    MOVEMENT_CHOICES = [
        ('IN', 'Приход'),
        ('OUT', 'Расход'),
    ]

    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name="Товар")
    movement_type = models.CharField(max_length=3, choices=MOVEMENT_CHOICES, verbose_name="Тип операции")
    quantity = models.PositiveIntegerField(verbose_name="Количество")
    operator = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name="Оператор")
    date = models.DateTimeField(auto_now_add=True, verbose_name="Дата операции")
    remark = models.CharField(max_length=255, blank=True, default='', verbose_name="Примечание")

    def __str__(self):
        return f"{self.get_movement_type_display()} {self.product.name} x{self.quantity}"

    class Meta:
        verbose_name = "Движение запасов"
        verbose_name_plural = "Движения запасов"
        ordering = ['-date', '-id']
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0),
                name='stockmovement_quantity_gt_0'
            )
        ]


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        CustomerProfile.objects.get_or_create(user=instance)