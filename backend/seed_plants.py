"""
Optional plant seeding script for PlantPulse
This script seeds the database with sample plants for demonstration purposes.
Run this script after setting up the database if you want some sample data.
"""

from app.db_setup import get_db
from app.api.v1.core.models import User, Plant
from app.security import hash_password

def seed_demo_data():
    """Seed database with demo users and plants"""
    db = next(get_db())
    try:
        # Create demo users if they don't exist
        if db.query(User).count() == 0:
            demo_users = [
                User(
                    first_name='Demo',
                    last_name='User',
                    email='demo@plantpulse.com',
                    password_hash=hash_password('demopassword')
                ),
                User(
                    first_name='Plant',
                    last_name='Lover',
                    email='plantlover@plantpulse.com',
                    password_hash=hash_password('plantsrock')
                )
            ]
            db.add_all(demo_users)
            db.commit()
            print("Created demo users")

        # Create sample plants if they don't exist
        if db.query(Plant).count() == 0:
            sample_plants = [
                Plant(
                    name="Monstera Deliciosa",
                    species="Monstera deliciosa",
                    care_level="Easy",
                    light_requirements="Bright indirect light",
                    water_frequency=7,
                    notes="Beautiful fenestrated leaves, great for beginners",
                    location="Living room",
                    user_id=1
                ),
                Plant(
                    name="Snake Plant",
                    species="Sansevieria trifasciata",
                    care_level="Easy",
                    light_requirements="Low to bright indirect light",
                    water_frequency=14,
                    notes="Very low maintenance, perfect for beginners",
                    location="Bedroom",
                    user_id=1
                ),
                Plant(
                    name="Fiddle Leaf Fig",
                    species="Ficus lyrata",
                    care_level="Hard",
                    light_requirements="Bright indirect light",
                    water_frequency=7,
                    notes="Dramatic large leaves but needs consistent care",
                    location="Near window",
                    user_id=2
                ),
                Plant(
                    name="Pothos",
                    species="Epipremnum aureum",
                    care_level="Easy",
                    light_requirements="Low to medium light",
                    water_frequency=10,
                    notes="Trailing vine, great for hanging baskets",
                    location="Bookshelf",
                    user_id=2
                ),
                Plant(
                    name="Peace Lily",
                    species="Spathiphyllum",
                    care_level="Medium",
                    light_requirements="Medium to bright indirect light",
                    water_frequency=5,
                    notes="Beautiful white flowers, tells you when it needs water",
                    location="Bathroom",
                    user_id=1
                )
            ]
            db.add_all(sample_plants)
            db.commit()
            print(f"Created {len(sample_plants)} sample plants")

        print("Demo data seeding completed!")
        
    except Exception as e:
        print(f"Error seeding demo data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("Seeding PlantPulse with demo data...")
    seed_demo_data() 