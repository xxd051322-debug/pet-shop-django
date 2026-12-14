from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .decorators import staff_required
from .forms import (
    ProductForm, OrderForm, RegisterForm,
    ProfileForm, CheckoutForm, StockReceiveForm
)
from .models import Product, Order, CustomerProfile, StockMovement, LOW_STOCK_THRESHOLD
from .serializers import OrderSerializer
from .services import create_order_from_cart, receive_stock


def index(request):
    products = Product.objects.all()[:6]
    return render(request, 'index.html', {
        'products': products,
        'categories': Product.CATEGORY_CHOICES,
    })


class ProductListView(ListView):
    model = Product
    template_name = 'product_list.html'
    context_object_name = 'products'
    paginate_by = 6

    def get_queryset(self):
        qs = Product.objects.all().order_by('name')
        category = self.request.GET.get('category')
        q = self.request.GET.get('q')
        max_price = self.request.GET.get('max_price')
        sort = self.request.GET.get('sort')

        if category:
            qs = qs.filter(category=category)
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(suitable_for__icontains=q) | Q(purpose__icontains=q))
        if max_price:
            try:
                qs = qs.filter(price__lte=float(max_price))
            except ValueError:
                pass
        if sort == 'price_asc':
            qs = qs.order_by('price')
        elif sort == 'price_desc':
            qs = qs.order_by('-price')
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Product.CATEGORY_CHOICES
        context['selected_category'] = self.request.GET.get('category', '')
        context['q'] = self.request.GET.get('q', '')
        context['max_price'] = self.request.GET.get('max_price', '')
        context['low_stock_threshold'] = LOW_STOCK_THRESHOLD
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = 'product_detail.html'
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_manage'] = self.request.user.has_perm('shop.change_product')
        return context


class ProductCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'product_form.html'
    success_url = reverse_lazy('product_list')
    permission_required = 'shop.add_product'


class ProductUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'product_form.html'
    success_url = reverse_lazy('product_list')
    permission_required = 'shop.change_product'


class ProductDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Product
    template_name = 'product_confirm_delete.html'
    success_url = reverse_lazy('product_list')
    permission_required = 'shop.delete_product'


def _get_cart_items(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0
    if cart:
        ids = []
        for k in cart.keys():
            try:
                ids.append(int(k))
            except ValueError:
                pass
        products = Product.objects.filter(id__in=ids)
        for p in products:
            qty = int(cart.get(str(p.id), 0))
            if qty > 0:
                subtotal = p.price * qty
                total += subtotal
                items.append({'product': p, 'quantity': qty, 'subtotal': subtotal})
    return items, total


def cart_view(request):
    items, total = _get_cart_items(request)
    return render(request, 'cart.html', {'cart_items': items, 'total': total})


def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    if product.stock <= 0:
        messages.error(request, "Товара нет на складе (库存不足)")
        return redirect('product_detail', pk=product_id)

    cart = request.session.get('cart', {})
    key = str(product_id)
    cart[key] = int(cart.get(key, 0)) + 1
    request.session['cart'] = cart
    messages.success(request, f"Товар «{product.name}» добавлен в корзину (已加入购物车)")
    return redirect('cart')


def cart_remove(request, product_id):
    cart = request.session.get('cart', {})
    cart.pop(str(product_id), None)
    request.session['cart'] = cart
    return redirect('cart')


def cart_update(request, product_id):
    if request.method == 'POST':
        qty = int(request.POST.get('quantity', 1))
        cart = request.session.get('cart', {})
        if qty <= 0:
            cart.pop(str(product_id), None)
        else:
            cart[str(product_id)] = qty
        request.session['cart'] = cart
    return redirect('cart')


@login_required
def checkout_view(request):
    items, total = _get_cart_items(request)
    if not items:
        messages.warning(request, "Корзина пуста (购物车为空)")
        return redirect('cart')

    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            address = form.cleaned_data['delivery_address']
            profile.delivery_address = address
            profile.save()
            try:
                order = create_order_from_cart(request.user, address, items)
            except ValidationError as e:
                messages.error(request, str(e))
                return redirect('cart')

            request.session['cart'] = {}
            messages.success(request, "Заказ успешно создан (订单创建成功)")
            return redirect('order_detail', pk=order.pk)
    else:
        form = CheckoutForm(initial={'delivery_address': profile.delivery_address})

    return render(request, 'checkout.html', {
        'cart_items': items,
        'total': total,
        'form': form,
    })


class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'order_list.html'
    context_object_name = 'orders'
    paginate_by = 5

    def get_queryset(self):
        qs = Order.objects.all().order_by('-date', '-id')
        user = self.request.user
        if not (user.is_staff or user.is_superuser):
            qs = qs.filter(client=user)

        status = self.request.GET.get('status')
        client_id = self.request.GET.get('client_id')
        can_search = user.is_staff or user.is_superuser or user.has_perm('shop.can_search_order')
        if can_search:
            if status:
                qs = qs.filter(status=status)
            if client_id:
                qs = qs.filter(client_id=client_id)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['status_choices'] = Order.STATUS_CHOICES
        context['can_search'] = user.is_staff or user.is_superuser or user.has_perm('shop.can_search_order')
        return context


class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = 'order_detail.html'
    context_object_name = 'order'

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_staff or user.is_superuser:
            return qs
        return qs.filter(client=user)


class OrderCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Order
    form_class = OrderForm
    template_name = 'order_form.html'
    success_url = reverse_lazy('order_list')
    permission_required = 'shop.add_order'


class OrderUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Order
    form_class = OrderForm
    template_name = 'order_form.html'
    success_url = reverse_lazy('order_list')
    permission_required = 'shop.change_order'


class OrderDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Order
    template_name = 'order_confirm_delete.html'
    success_url = reverse_lazy('order_list')
    permission_required = 'shop.delete_order'


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация успешна (注册成功)")
            return redirect('product_list')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


@login_required
def profile_view(request):
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST)
        if form.is_valid():
            request.user.email = form.cleaned_data['email']
            request.user.save()
            profile.delivery_address = form.cleaned_data['delivery_address']
            profile.save()
            messages.success(request, "Профиль обновлен (资料已更新)")
            return redirect('profile')
    else:
        form = ProfileForm(initial={
            'email': request.user.email,
            'delivery_address': profile.delivery_address,
        })
    return render(request, 'profile.html', {'form': form, 'profile': profile})


@login_required
@staff_required
def manager_dashboard(request):
    return render(request, 'manager_dashboard.html', {
        'products_count': Product.objects.count(),
        'orders_count': Order.objects.count(),
        'orders_new': Order.objects.filter(status='Новый').count(),
        'low_stock_products': Product.objects.filter(stock__lt=LOW_STOCK_THRESHOLD),
        'low_stock_threshold': LOW_STOCK_THRESHOLD,
    })


@login_required
@staff_required
def stock_receive_view(request):
    if request.method == 'POST':
        form = StockReceiveForm(request.POST)
        if form.is_valid():
            receive_stock(
                form.cleaned_data['product'].pk,
                form.cleaned_data['quantity'],
                request.user,
                form.cleaned_data['remark'],
            )
            messages.success(request, "Приход оформлен (入库成功)")
            return redirect('stock_movements')
    else:
        form = StockReceiveForm()
    return render(request, 'stock_receive.html', {'form': form})


@login_required
@staff_required
def stock_movements_view(request):
    movements = StockMovement.objects.select_related('product', 'operator').all()
    return render(request, 'stock_movements.html', {'movements': movements})


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by('-date', '-id')
    serializer_class = OrderSerializer

    @action(detail=False, methods=['get'])
    def search(self, request):
        qs = self.get_queryset()
        status = request.query_params.get('status')
        client_id = request.query_params.get('client_id')
        if status:
            qs = qs.filter(status=status)
        if client_id:
            qs = qs.filter(client_id=client_id)

        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)