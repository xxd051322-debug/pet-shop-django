from datetime import date
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Product, Order, StockMovement


class InsufficientStockError(ValidationError):
    pass


def receive_stock(product_id, quantity, operator, remark=''):
    if quantity <= 0:
        raise ValidationError("Количество должно быть больше нуля")
    with transaction.atomic():
        product = Product.objects.select_for_update().get(pk=product_id)
        product.stock += quantity
        product.save(update_fields=['stock'])
        StockMovement.objects.create(
            product=product,
            movement_type='IN',
            quantity=quantity,
            operator=operator,
            remark=remark
        )
    return product


def create_order_from_cart(user, delivery_address, cart_items):
    if not cart_items:
        raise ValidationError("Корзина пуста")

    product_ids = sorted([
        int(item['product'].pk)
        for item in cart_items
        if int(item['quantity']) > 0
    ])
    if not product_ids:
        raise ValidationError("Корзина пуста")

    with transaction.atomic():
        products = {
            p.pk: p
            for p in Product.objects.select_for_update()
            .filter(pk__in=product_ids)
            .order_by('pk')
        }

        order_items = []
        total = 0

        for item in cart_items:
            qty = int(item['quantity'])
            if qty <= 0:
                continue

            product = products[item['product'].pk]
            if product.stock < qty:
                raise InsufficientStockError(
                    f"Недостаточно товара «{product.name}»: остаток {product.stock}, требуется {qty}"
                )

            product.stock -= qty
            product.save(update_fields=['stock'])

            subtotal = product.price * qty
            total += subtotal
            order_items.append({
                'product_id': product.id,
                'name': product.name,
                'price': product.price,
                'quantity': qty,
            })

            StockMovement.objects.create(
                product=product,
                movement_type='OUT',
                quantity=qty,
                operator=user,
                remark=f"Заказ клиента {user.username}"
            )

        order = Order.objects.create(
            client=user,
            date=date.today(),
            status='Новый',
            total_sum=round(total, 2),
            delivery_address=delivery_address,
            items=order_items,
        )
    return order