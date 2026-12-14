# Зоомагазин: учёт товаров, корзины и заказов / 宠物用品商店订单管理系统

Учебный проект на Django + DRF: каталог товаров для домашних животных, корзина, оформление заказов, управление статусами, разграничение прав доступа и REST API.

基于 Django + DRF 的宠物用品商店系统：商品目录、购物车、订单创建、订单状态管理、权限控制与 REST API。

**Студент / 学生:** Сюй До  
**Стек / 技术栈:** Python 3.13, Django 4.2+, Django REST Framework, SQLite  
**Репозиторий / 仓库:** https://github.com/xxd051322-debug/pet-shop-django

## 1. О проекте / 项目简介

**Русский:**  
Система предназначена для розничного магазина товаров для домашних животных. Товары хранятся в каталоге с характеристиками и остатками; клиент просматривает каталог, фильтрует по категории/цене/поиску, добавляет товары в корзину и оформляет заказ. Заказ фиксирует дату, статус, общую сумму, адрес доставки и позиции. Администратор управляет товарами, заказами и пользователями. Доступ разделён по ролям: администратор и клиент. Дополнительно реализован REST API для работы с заказами: CRUD, поиск и пагинация.

**中文:**  
本系统面向宠物用品零售商店。商品保存在商品目录中，包含分类、价格、库存和详细属性；客户可以浏览商品、按分类/价格/关键词筛选、加入购物车并创建订单。订单记录日期、状态、总金额、收货地址和商品明细。管理员负责管理商品、订单和用户。系统按角色划分权限：管理员与普通客户。此外还实现了订单 REST API：增删改查、搜索和分页。

## 2. Возможности / 功能

**Русский:**
- **Товары:** название, категория (5 типов), цена, остаток на складе, срок годности, размер, сезон, цвет, назначение, эффект, признак звука.
- **Каталог:** фильтр по категории, поиск по названию/назначению, фильтр по максимальной цене, сортировка по цене, пагинация.
- **Корзина:** хранение в сессии, добавление/удаление/изменение количества.
- **Заказы:** оформление из корзины, статусы «Новый / Подтверждён / Собирается / Отправлен / Выполнен», автоматический расчёт суммы.
- **Роли и права:** клиент видит только свои заказы; администратор видит все заказы, может создавать/редактировать/удалять товары и заказы.
- **Поиск заказов:** по статусу и ID клиента для администратора и пользователей с правом `can_search_order`.
- **Админ-панель Django:** управление товарами, профилями клиентов и заказами.
- **REST API:** `/api/orders/` — CRUD, `/api/orders/search/` — поиск с пагинацией.
- **Валидация:** дата заказа не может быть будущей; сумма не может быть отрицательной.
- **Интерфейс:** шаблоны Django, русский язык с китайскими подписями.

**中文:**
- **商品管理：** 名称、5 种分类、价格、库存、保质期、尺寸、季节、颜色、用途、效果、是否发声。
- **商品目录：** 按分类筛选、按名称/用途搜索、按最高价格筛选、按价格排序、分页。
- **购物车：** 基于 session 保存，支持添加、删除、修改数量。
- **订单：** 从购物车结算生成，状态包括“新订单 / 已确认 / 备货中 / 已发货 / 已完成”，自动计算总金额。
- **角色权限：** 普通客户只能查看自己的订单；管理员可查看全部订单，并可增删改商品和订单。
- **订单搜索：** 支持按状态和客户 ID 搜索（管理员及拥有 `can_search_order` 权限的用户）。
- **Django 后台：** 管理商品、客户资料和订单。
- **REST API：** `/api/orders/` 提供增删改查，`/api/orders/search/` 提供搜索与分页。
- **数据验证：** 订单日期不能是未来日期；金额不能为负数。
- **界面：** Django 模板，俄语为主，辅以中文说明。

## 3. Роли и права / 角色与权限

| Действие / 功能 | Администратор / 管理员 | Клиент / 普通客户 |
|---|---|---|
| Главная страница / 首页 | ✅ | ✅ |
| Каталог товаров / 商品目录 | ✅ | ✅ |
| Детали товара / 商品详情 | ✅ | ✅ |
| Добавление в корзину / 加入购物车 | ✅ | ✅ |
| Оформление заказа / 创建订单 | ✅ | ✅ |
| Просмотр своих заказов / 查看自己订单 | ✅ | ✅ |
| Просмотр всех заказов / 查看全部订单 | ✅ | ❌ |
| Поиск заказов по статусу и клиенту / 按状态和客户搜索 | ✅ | ❌ |
| Создание/редактирование/удаление товара / 商品增删改 | ✅ | ❌ |
| Редактирование/удаление заказа / 订单编辑删除 | ✅ | ❌ |
| Панель администратора `/manager/` / 管理员面板 | ✅ | ❌ (403) |
| Django Admin `/admin/` / Django 后台 | ✅ | ❌ |
| REST API 订单 CRUD 与搜索 | ✅ | ✅ |

## 4. Технологии / 技术栈

- Python 3.13, Django 4.2+, Django REST Framework 3.14+, SQLite 3
- Основные модели: `Product`, `CustomerProfile`, `Order`
- Миграция приложения `shop`: `0001_initial.py`
- Маршруты: каталог, корзина, заказы, пользователи, REST API
- Шаблоны Django + базовый шаблон `base.html`
- Аутентификация: `django.contrib.auth`, формы регистрации/входа, `LoginRequiredMixin`, `PermissionRequiredMixin`
- Валидация: `validate_not_future_date`, `MinValueValidator`
- REST API: `ModelViewSet`, `@action(search)`, `PageNumberPagination`
- Права: `add_product`, `change_product`, `delete_product`, `add_order`, `change_order`, `delete_order`, `can_search_order`

**中文说明：** 后端使用 Django 与 DRF；数据库为 SQLite；商品、客户资料、订单为核心模型；权限通过 `LoginRequiredMixin`、`PermissionRequiredMixin` 与模板中的 `{% if perms... %}` 控制；订单日期校验禁止未来日期；API 使用 `ModelViewSet` 自动提供 CRUD，并自定义搜索与分页。

## 5. Структура базы данных / 数据库结构

| Модель / 模型 | Назначение / 用途 | Ключевые поля и правила / 关键字段与规则 |
|---|---|---|
| `User` | Пользователь / 用户 | username, password, email, is_staff, is_superuser |
| `CustomerProfile` | Профиль клиента / 客户资料 | user (OneToOne), delivery_address |
| `Product` | Товар / 商品 | name, category(choices), price, stock, suitable_for, expiration_date, size, season, color, purpose, effect, sound |
| `Order` | Заказ / 订单 | client(FK User), date(не будущая), status(5 вариантов), total_sum, delivery_address, items(JSON), permission `can_search_order` |

**Русский:**  
`Order.client` → `User` (`on_delete=CASCADE`); `CustomerProfile.user` → `User` (`OneToOneField`, автоматическое создание через сигнал `post_save`); список позиций заказа хранится в `JSONField` (`items`). Категория товара задаётся выбором (`choices`).

**中文:**  
`Order.client` 关联 `User`；`CustomerProfile.user` 与 `User` 一对一，并通过 `post_save` 信号自动创建；订单商品明细使用 `JSONField` 存储；商品分类使用 `choices` 而非单独分类表。

## 6. Страницы приложения / 页面说明

| URL | Страница / 页面 | Назначение / 用途 |
|---|---|---|
| `/` | Главная / 首页 | 商店入口、分类入口、热门商品 |
| `/products/` | Каталог товаров / 商品列表 | 分类/搜索/价格筛选/排序/分页 |
| `/products/<int:pk>/` | Карточка товара / 商品详情 | 查看商品详细属性与加入购物车 |
| `/products/create/` | Создание товара / 创建商品 | 管理员添加商品 |
| `/products/<int:pk>/edit/` | Редактирование товара / 编辑商品 | 管理员修改商品 |
| `/products/<int:pk>/delete/` | Удаление товара / 删除商品 | 管理员删除商品 |
| `/cart/` | Корзина / 购物车 | 查看、修改数量、删除商品 |
| `/checkout/` | Оформление заказа / 结算下单 | 填写地址并生成订单 |
| `/orders/` | Список заказов / 订单列表 | 客户看自己的订单；管理员看全部并搜索 |
| `/orders/<int:pk>/` | Детали заказа / 订单详情 | 查看订单状态、金额、商品明细 |
| `/orders/create/` | Создание заказа / 创建订单 | 管理员手动创建订单 |
| `/orders/<int:pk>/edit/` | Редактирование заказа / 编辑订单 | 管理员修改订单 |
| `/orders/<int:pk>/delete/` | Удаление заказа / 删除订单 | 管理员删除订单 |
| `/register/` | Регистрация / 注册 | 客户注册 |
| `/accounts/login/` | Вход / 登录 | 登录页面 |
| `/profile/` | Личный кабинет / 个人中心 | 修改邮箱和配送地址 |
| `/manager/` | Панель администратора / 管理员面板 | 统计信息与快捷入口 |
| `/admin/` | Django Admin / Django 后台 | 管理模型与用户 |
| `/api/orders/` | REST API 订单列表 / CRUD | 订单增删改查、分页 |
| `/api/orders/search/` | REST API 搜索 | 按 `status`、`client_id` 搜索 |

## 7. Структура проекта / 项目结构

```text
sj/
├── manage.py
├── requirements.txt
├── .gitignore
├── README.md
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── shop/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   ├── views.py
│   ├── tests.py
│   └── migrations/
│       └── 0001_initial.py
└── templates/
    ├── base.html
    ├── index.html
    ├── product_list.html
    ├── product_detail.html
    ├── product_form.html
    ├── product_confirm_delete.html
    ├── cart.html
    ├── checkout.html
    ├── order_list.html
    ├── order_detail.html
    ├── order_form.html
    ├── order_confirm_delete.html
    ├── register.html
    ├── profile.html
    ├── manager_dashboard.html
    └── registration/
        └── login.html
```

## 8. Запуск / 运行说明

**Требования:** Python 3.10+ (проверено на 3.13), pip.

```bash
git clone https://github.com/xxd051322-debug/pet-shop-django.git
cd pet-shop-django

python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

После запуска откройте:
- приложение — `http://127.0.0.1:8000/`
- административная панель — `http://127.0.0.1:8000/admin/`
- REST API — `http://127.0.0.1:8000/api/orders/`

**Примечание / 说明:** база данных `db.sqlite3` в репозиторий не включена. После миграций создайте суперпользователя командой `createsuperuser`, затем добавьте товары через `/admin/` или страницу создания товара. Для обычного клиента можно зарегистрироваться через `/register/`.

仓库不包含 `db.sqlite3`。执行迁移后，请用 `createsuperuser` 创建管理员，然后在 `/admin/` 或商品创建页面添加商品；普通客户可通过 `/register/` 注册。

## 9. Проверка / 检查

```bash
python manage.py check
python manage.py test shop
```

**中文：** `manage.py check` 无问题；`manage.py test shop` 测试通过。

## 10. Репозиторий / 仓库地址

https://github.com/xxd051322-debug/pet-shop-django