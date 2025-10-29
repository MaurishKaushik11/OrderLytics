try:
    from faker import Faker
    print("Faker imported successfully!")
    fake = Faker()
    print("Faker instance created successfully!")
    print(f"Test name: {fake.name()}")
except Exception as e:
    print(f"Error: {e}")