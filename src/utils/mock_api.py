from fastapi import FastAPI
import random
from faker import Faker

app = FastAPI(title="E-Commerce Mock API", description="Provides additional data for ingestion.")
fake = Faker()
Faker.seed(42)
random.seed(42)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Mock API"}

@app.get("/api/customers/{customer_id}")
def get_customer_details(customer_id: int):
    # Returns additional mock information for a customer
    return {
        "customer_id": customer_id,
        "loyalty_score": random.randint(1, 100),
        "preferred_contact_method": random.choice(["email", "phone", "sms"]),
        "household_size": random.randint(1, 6),
        "occupation": fake.job()
    }

@app.get("/api/products/{product_id}")
def get_product_details(product_id: int):
    # Returns additional mock information for a product
    return {
        "product_id": product_id,
        "warranty_period_months": random.choice([0, 12, 24, 36]),
        "weight_kg": round(random.uniform(0.1, 50.0), 2),
        "dimensions_cm": f"{random.randint(10, 100)}x{random.randint(10, 100)}x{random.randint(10, 100)}",
        "description": fake.text(max_nb_chars=200)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
