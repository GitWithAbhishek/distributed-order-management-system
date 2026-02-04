# Distributed Order Management System (OMS)

A production-ready, containerized backend system built with **Django** and **Django REST Framework**. This project manages high-volume product data, store inventories, and a reliable ordering system with a focus on data integrity and performance.



## 🚀 Key Features

### 1. Reliable Order Lifecycle
* **Atomic Integrity**: Uses `transaction.atomic()` for the `POST /orders/` endpoint to ensure stock deduction is an "all-or-nothing" operation.
* **Consistency**: Orders are automatically marked as `REJECTED` if the store's `quantity` is insufficient for any item in the cart.
* **Background Processing**: Integrated **Celery** with **Redis** to handle non-blocking tasks, such as order confirmation logs or simulation.

### 2. High-Performance Search & Autocomplete
* **Redis Caching**: The autocomplete API (`/api/search/suggest/`) uses Redis for sub-millisecond responses.
* **Search Optimization**: Results prioritize prefix matching and only trigger for queries with **3+ characters** to reduce server load.
* **N+1 Prevention**: Optimized listing APIs using `.select_related()` and `.prefetch_related()` to efficiently handle 1,000+ products.

### 3. Data Volume & Seeding
* **Volume**: Includes a custom management command to generate **10+ categories**, **1,000+ products**, and **20+ stores**.
* **Inventory**: Automatically assigns **300+ unique products** to each store with randomized stock levels.

---
## 📂Project Structure

```text
Project-Django/
├── project/                # Main Django project directory
│   ├── orders/             # Order management (Atomic transactions, tasks)
│   ├── products/           # Product & Category data (Search logic, Seeding)
│   ├── stores/             # Store & Inventory (Constraints, quantity tracking)
│   ├── search/             # Redis-cached autocomplete logic
│   ├── project/            # Django settings, Celery config, and URLs
│   ├── manage.py           # Django CLI
│   ├── Dockerfile          # Web service configuration
│   ├── docker-compose.yml  # Multi-container orchestration (App, DB, Redis, Celery)
│   └── requirements.txt    # Project dependencies
├── venv/                   # Local virtual environment (ignored by git)
└── .gitignore              # Git exclusion rules
```
---


## 🛠 Tech Stack
* **Framework**: Django, Django REST Framework
* **Database**: PostgreSQL 15
* **Caching/Broker**: Redis 7
* **Task Queue**: Celery
* **Environment**: Docker & Docker Compose

---

## 📦 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone [https://github.com/GitWithAbhishek/distributed-order-management-system.git](https://github.com/GitWithAbhishek/distributed-order-management-system.git)
   cd Project-Django

2. **Start the containers**:
   ```bash
   docker compose up --build -d

3. **Initialize Database & Seed Data**:
   ```bash
   docker compose exec web python manage.py migrate
   docker compose exec web python manage.py seed_data

4. **Create Admin User**:
   ```bash
   docker compose exec web python manage.py createsuperuser

---

## 🧪 Testing

The project includes automated test cases to verify the atomic order logic and stock constraints.
   ```bash
   docker compose exec web python manage.py test
