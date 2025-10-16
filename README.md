# Product Categorization System

An AI-powered product categorization system that uses OpenAI's GPT models to automatically categorize products based on their descriptions. The system consists of a Laravel API backend and a Django processing service.

## Prerequisites

### PHP Backend (Laravel)
- PHP >= 8.2
- Composer
- MySQL >= 8.0
- Node.js >= 18 (for asset compilation)
- Laravel CLI

### Python Processing Service
- Python >= 3.13
- pip
- virtualenv
- OpenAI API key

## Installation

### 1. Clone the Repository
```bash
git clone [repository-url]
cd spd_test
```

### 2. PHP Backend Setup
```bash
cd php
composer install
npm install
cp .env.example .env
php artisan key:generate
```

Configure your `.env` file with database credentials and other settings:
```env
DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=product_categorizer
DB_USERNAME=your_username
DB_PASSWORD=your_password

QUEUE_CONNECTION=database
```

### 3. Python Service Setup
```bash
cd ../python
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Configure your Python service `.env` file:
```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4  # or your preferred model
BATCH_SIZE=16
COST_PER_1K_TOKENS_USD=0.002
```

## Database Setup

### Create and Migrate Database
```bash
cd ../php
php artisan migrate
php artisan db:seed
```

This will create the following tables:
- categories
- products
- jobs (for queue processing)
- failed_jobs
- cache

### Schema Overview

#### Categories Table
```sql
CREATE TABLE categories (
    id bigint unsigned NOT NULL AUTO_INCREMENT,
    name varchar(255) NOT NULL,
    description text,
    created_at timestamp NULL DEFAULT NULL,
    updated_at timestamp NULL DEFAULT NULL,
    PRIMARY KEY (id)
);
```

#### Products Table
```sql
CREATE TABLE products (
    id bigint unsigned NOT NULL AUTO_INCREMENT,
    name varchar(255) NOT NULL,
    description text,
    category_id bigint unsigned NULL,
    price decimal(10,2) NOT NULL,
    stock int NOT NULL DEFAULT 0,
    created_at timestamp NULL DEFAULT NULL,
    updated_at timestamp NULL DEFAULT NULL,
    PRIMARY KEY (id),
    FOREIGN KEY (category_id) REFERENCES categories(id)
);
```

## Running the Services

### Start Laravel API (Port 8001)
```bash
cd php
php artisan serve --port=8001
```

### Start Django Processing Service (Port 8004)
```bash
cd python
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python manage.py runserver 8004
```

## API Documentation

### Product Upload and Categorization

#### Upload Products (CSV)
```http
POST /api/products/upload
Content-Type: multipart/form-data

file: products.csv
```

Response:
```json
{
    "job_id": "12345",
    "status": "processing",
    "message": "File uploaded successfully and queued for processing"
}
```

#### Check Processing Status
```http
GET /api/products/status/{job_id}
```

Response:
```json
{
    "status": "completed",
    "processed": 150,
    "total": 150,
    "categories": {
        "Electronics": 45,
        "Fashion": 35,
        "Home & Living": 70
    }
}
```

#### Get Categorized Products
```http
GET /api/products
```

Response:
```json
{
    "data": [
        {
            "id": 1,
            "name": "iPhone 14 Pro",
            "description": "Latest Apple smartphone",
            "category": "Electronics",
            "price": "999.99",
            "stock": 50
        }
    ],
    "meta": {
        "current_page": 1,
        "total": 150,
        "per_page": 15
    }
}
```

### Categories

#### List Categories
```http
GET /api/categories
```

Response:
```json
{
    "data": [
        {
            "id": 1,
            "name": "Electronics",
            "product_count": 45
        }
    ]
}
```

## Testing

### PHP Backend Tests
```bash
cd php
php artisan test
```

### Python Service Tests
```bash
cd python
python manage.py test
```

### Load Testing
The repository includes a load testing script:
```bash
cd python
python load_test.py
```

## Demo Credentials

### API Access
```
URL: http://localhost:8001
```

### Test CSV Format
```csv
name,description,price,stock
iPhone 14 Pro,Latest Apple smartphone with A16 chip,999.99,50
Nike Air Max,Classic running shoes with air cushioning,129.99,75
```

## Monitoring and Debugging

### Laravel Logs
```bash
tail -f php/storage/logs/laravel.log
```

### Django Logs
```bash
tail -f python/logs/django.log
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.