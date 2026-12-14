from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from .models import Product, Order, StockMovement, LOW_STOCK_THRESHOLD
from .services import receive_stock, create_order_from_cart, InsufficientStockError


class ShopTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user('admin_test', password='pass12345', is_staff=True, is_superuser=True)
        self.user = User.objects.create_user('user_test', password='pass12345')
        self.product = Product.objects.create(
            name='Корм', category='корм', price=100.0, stock=20, suitable_for='собаки'
        )

    def test_manager_requires_login(self):
        resp = self.client.get(reverse('manager_dashboard'))
        self.assertEqual(resp.status_code, 302)

    def test_regular_user_forbidden_manager(self):
        self.client.login(username='user_test', password='pass12345')
        resp = self.client.get(reverse('manager_dashboard'))
        self.assertEqual(resp.status_code, 403)

    def test_admin_can_access_manager(self):
        self.client.login(username='admin_test', password='pass12345')
        resp = self.client.get(reverse('manager_dashboard'))
        self.assertEqual(resp.status_code, 200)

    def test_receive_stock(self):
        receive_stock(self.product.pk, 5, self.admin, 'test')
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 25)
        self.assertEqual(StockMovement.objects.filter(product=self.product, movement_type='IN').count(), 1)

    def test_checkout_decreases_stock_and_creates_movement(self):
        order = create_order_from_cart(self.user, 'addr', [{'product': self.product, 'quantity': 3}])
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 17)
        self.assertEqual(order.total_sum, 300.0)
        self.assertEqual(StockMovement.objects.filter(product=self.product, movement_type='OUT').count(), 1)

    def test_insufficient_stock(self):
        with self.assertRaises(InsufficientStockError):
            create_order_from_cart(self.user, 'addr', [{'product': self.product, 'quantity': 999}])
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 20)
        self.assertEqual(Order.objects.count(), 0)

    def test_low_stock_property(self):
        p = Product.objects.create(
            name='Игрушка', category='игрушки', price=50.0, stock=LOW_STOCK_THRESHOLD - 1, suitable_for='кошки'
        )
        self.assertTrue(p.is_low_stock)