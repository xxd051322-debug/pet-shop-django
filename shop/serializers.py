from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Order


class OrderSerializer(serializers.ModelSerializer):
    client_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source='client'
    )

    class Meta:
        model = Order
        fields = ['id', 'client_id', 'date', 'status', 'total_sum', 'delivery_address', 'items']