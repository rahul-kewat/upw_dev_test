import csv
import random
from decimal import Decimal

# Product templates by category
electronics = [
    ("Smartphone", "Advanced {brand} phone with {storage}GB storage and {camera}MP camera", 499, 1499),
    ("Laptop", "{brand} laptop with {processor} processor, {ram}GB RAM, {storage}GB SSD", 699, 2499),
    ("Headphones", "{brand} {type} headphones with {feature}", 29, 399),
    ("Smart Watch", "{brand} smartwatch with {feature} and {battery} battery life", 99, 699),
    ("TV", "{brand} {size}-inch {resolution} Smart TV with HDR", 299, 2999),
]

fashion = [
    ("Jeans", "{brand} {style} jeans in {color} wash", 29, 199),
    ("T-Shirt", "{brand} {style} t-shirt in {color}", 15, 89),
    ("Sneakers", "{brand} {style} sneakers in {color}", 49, 299),
    ("Dress", "{style} dress in {color} with {feature}", 39, 399),
    ("Jacket", "{brand} {style} jacket in {color}", 59, 499),
]

home = [
    ("Coffee Maker", "{brand} coffee maker with {feature} and {capacity} capacity", 29, 499),
    ("Blender", "{brand} blender with {speed} speeds and {feature}", 39, 299),
    ("Bedding Set", "{size} {material} bedding set in {color}", 49, 299),
    ("Sofa", "{style} sofa in {color} {material}", 299, 2999),
    ("Lamp", "{style} lamp with {feature} in {color}", 29, 399),
]

brands = {
    'electronics': ['Samsung', 'Apple', 'Sony', 'LG', 'Dell', 'HP', 'Lenovo', 'Asus'],
    'fashion': ['Nike', 'Adidas', 'Levi\'s', 'H&M', 'Zara', 'Under Armour', 'Gap', 'Calvin Klein'],
    'home': ['KitchenAid', 'Ninja', 'Cuisinart', 'Dyson', 'iRobot', 'Philips', 'Breville', 'Shark'],
}

colors = ['Black', 'White', 'Gray', 'Blue', 'Red', 'Navy', 'Brown', 'Green']
styles = ['Classic', 'Modern', 'Casual', 'Premium', 'Sport', 'Luxury', 'Basic', 'Professional']
features = ['Wireless Charging', 'Water Resistant', 'Noise Cancelling', 'Smart Features', 'Premium Design']
materials = ['Cotton', 'Leather', 'Polyester', 'Wool', 'Silk', 'Linen', 'Velvet', 'Denim']

def generate_description(template, category):
    brand = random.choice(brands[category])
    desc = template.format(
        brand=brand,
        color=random.choice(colors),
        style=random.choice(styles),
        feature=random.choice(features),
        material=random.choice(materials),
        storage=random.choice([64, 128, 256, 512, 1024]),
        ram=random.choice([4, 8, 16, 32, 64]),
        processor=random.choice(['Intel i5', 'Intel i7', 'Intel i9', 'AMD Ryzen 5', 'AMD Ryzen 7', 'AMD Ryzen 9']),
        camera=random.choice([12, 24, 48, 64, 108]),
        type=random.choice(['Wireless', 'Over-ear', 'In-ear', 'Sport']),
        battery=random.choice(['24h', '36h', '48h', '72h']),
        size=random.choice(['32', '43', '50', '55', '65', '75']),
        resolution=random.choice(['4K', '8K', 'QLED', 'OLED']),
        speed=random.choice(['3', '5', '7', '10']),
        capacity=random.choice(['12-cup', '10-cup', '8-cup'])
    )
    return desc

def generate_test_data(filename, count=1200):
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['name', 'description', 'price', 'stock'])
        
        categories = {
            'electronics': electronics,
            'fashion': fashion,
            'home': home
        }
        
        for _ in range(count):
            category = random.choice(list(categories.keys()))
            template = random.choice(categories[category])
            base_name, desc_template, min_price, max_price = template
            
            name = f"{random.choice(brands[category])} {base_name}"
            description = generate_description(desc_template, category)
            price = round(Decimal(random.uniform(min_price, max_price)), 2)
            stock = random.randint(0, 500)
            
            writer.writerow([name, description, price, stock])

# Generate test files
generate_test_data('test_files/large_inventory.csv', 1200)