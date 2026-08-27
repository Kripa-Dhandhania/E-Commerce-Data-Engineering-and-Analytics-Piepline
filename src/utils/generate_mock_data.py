import csv
import random
import os
from faker import Faker
from datetime import datetime, timedelta

def generate_mock_data():
    fake = Faker()
    Faker.seed(42)
    random.seed(42)

    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    raw_dir = os.path.join(base_dir, 'data', 'raw')
    os.makedirs(raw_dir, exist_ok=True)

    print("Generating stores...")
    stores = []
    with open(os.path.join(raw_dir, 'stores.csv'), 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['store_id', 'store_name', 'city', 'state'])
        for i in range(1, 21):
            store = [
                i,
                f"{fake.company()} Store",
                fake.city(),
                fake.state_abbr()
            ]
            stores.append(store)
            writer.writerow(store)

    print("Generating products...")
    products = []
    categories = ['Electronics', 'Clothing', 'Home', 'Toys', 'Sports']
    with open(os.path.join(raw_dir, 'products.csv'), 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['product_id', 'product_name', 'category', 'subcategory', 'price', 'supplier_id'])
        for i in range(1, 101):
            category = random.choice(categories)
            product = [
                i,
                fake.ecommerce_name() if hasattr(fake, 'ecommerce_name') else f"Product {i}",
                category,
                f"Sub_{category}_{random.randint(1,5)}",
                round(random.uniform(5.0, 500.0), 2),
                random.randint(1, 10)
            ]
            products.append(product)
            writer.writerow(product)

    print("Generating customers...")
    customers = []
    with open(os.path.join(raw_dir, 'customers.csv'), 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['customer_id', 'first_name', 'last_name', 'email', 'city', 'state', 'signup_date'])
        for i in range(1, 1001):
            customer = [
                i,
                fake.first_name(),
                fake.last_name(),
                fake.email(),
                fake.city(),
                fake.state_abbr(),
                fake.date_between(start_date='-2y', end_date='today').isoformat()
            ]
            customers.append(customer)
            writer.writerow(customer)

    print("Generating orders & order items...")
    order_items = []
    with open(os.path.join(raw_dir, 'orders.csv'), 'w', newline='') as f_orders, \
         open(os.path.join(raw_dir, 'order_items.csv'), 'w', newline='') as f_items:
        
        order_writer = csv.writer(f_orders)
        order_writer.writerow(['order_id', 'customer_id', 'order_date', 'store_id', 'payment_method', 'order_status'])
        
        item_writer = csv.writer(f_items)
        item_writer.writerow(['order_item_id', 'order_id', 'product_id', 'quantity', 'unit_price'])
        
        order_item_id = 1
        for order_id in range(1, 5001):
            customer_id = random.randint(1, len(customers))
            store_id = random.randint(1, len(stores))
            order_date = fake.date_time_between(start_date='-1y', end_date='now').strftime('%Y-%m-%d %H:%M:%S')
            payment_method = random.choice(['Credit Card', 'PayPal', 'Debit Card', 'Cash'])
            order_status = random.choices(['Completed', 'Pending', 'Cancelled'], weights=[80, 15, 5])[0]
            
            order_writer.writerow([order_id, customer_id, order_date, store_id, payment_method, order_status])
            
            num_items = random.randint(1, 5)
            for _ in range(num_items):
                product = random.choice(products)
                quantity = random.randint(1, 3)
                item_writer.writerow([order_item_id, order_id, product[0], quantity, product[4]])
                order_item_id += 1
                
    print("Data generation complete.")

if __name__ == '__main__':
    generate_mock_data()
