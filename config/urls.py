from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from shop.views import OrderViewSet

router = DefaultRouter()
router.register(r'orders', OrderViewSet, basename='api-order')

urlpatterns = [
    path('admin/', admin.site.urls), # Django后台
    path('accounts/', include('django.contrib.auth.urls')), # 登录/登出
    path('api/', include(router.urls)), # REST API
    path('', include('shop.urls')), # 前台页面
]