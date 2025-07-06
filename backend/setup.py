from app.db_setup import get_db
from app.api.v1.core.models import Gender, User, Exercise, Source, BodyPart, ExerciseEquipment, ExerciseType, UserProfile, Workout, workout_exercise_association
import pandas as pd
import os

def seed_data():
    db = next(get_db())
    try:
        # Seed genders
        if db.query(Gender).count() == 0:
            genders = [
                Gender(name='male'),
                Gender(name='female'),
                Gender(name='other')
            ]
            db.add_all(genders)
            db.commit()

        #    Seed sources
        if db.query(Source).count() == 0:
            sources = [
                Source(name='standard'),
                Source(name='ai_tailored'),
                Source(name='ai_generated'),
                Source(name='custom')
            ]
            db.add_all(sources)
            db.commit()
            
        # Seed exercises from Enhanced CSV
        if db.query(Exercise).count() == 0:
            try:
                print("Loading enhanced exercise dataset...")
                df = pd.read_csv('enhanced_exercises.csv')
                print(f"Loaded enhanced dataset with {len(df)} exercises")
            except FileNotFoundError:
                print("Enhanced dataset not found, using original dataset")
                df = pd.read_csv('exercises.csv')
                
            df = df.fillna('')
            
            # Try to load descriptions from the dataset first
            descriptions = []
            if 'description' not in df.columns:
                print("Loading descriptions from desc.csv")
                try:
                    with open('desc.csv', 'r', encoding='utf-8') as f:
                        descriptions = [line.strip() for line in f.readlines()]
                except Exception as e:
                    print(f"Error loading descriptions: {e}")
            
            # Create exercises
            for idx, row in df.iterrows():
                # Get description from either the dataset or desc.csv
                if 'description' in df.columns:
                    description = row['description']
                else:
                    description = descriptions[idx] if idx < len(descriptions) else ""
                
                exercise = Exercise(
                    title=row['Title'],
                    type=row['Type'],
                    body_part=row['BodyPart'],
                    equipment=str(row['Equipment']),
                    level=row['Level'],
                    description=description,
                    main_muscle=row.get('main_muscle', ''),
                    secondary_muscles=row.get('secondary_muscles', ''),
                    source_id=1,
                    created_by_user_id=None,
                    based_on_exercise_id=None,
                    baseline_reps=row.get('baseline_reps', None),
                    baseline_sets=row.get('baseline_sets', None),
                    baseline_weight=row.get('baseline_weight', None),
                    baseline_duration=row.get('baseline_duration', None),
                    baseline_distance=row.get('baseline_distance', None)
                )
                db.add(exercise)
            
            db.commit()

            # Seed body parts
            if db.query(BodyPart).count() == 0:
                body_parts = df['BodyPart'].unique().tolist()
                for body_part in body_parts:
                    if body_part: # Skip empty values
                        db.add(BodyPart(name=body_part))                

            # Seed equipment
            if db.query(ExerciseEquipment).count() == 0:
                equipment_list = df['Equipment'].unique().tolist()
                for eq in equipment_list:
                    if eq: # Skip empty values
                        db.add(ExerciseEquipment(name=eq))

            # Seed exercise types
            if db.query(ExerciseType).count() == 0:
                exercise_types = df['Type'].unique().tolist()
                for exercise_type in exercise_types:
                    if exercise_type: # Skip empty values
                        db.add(ExerciseType(name=exercise_type))
                
            db.commit()
        
        #User Dummy Data
        if db.query(User).count() == 0:
            users = [
                User(first_name='Noel', last_name='Dengg', email='noel@example.com', password_hash='password1'),
                User(first_name='Markus', last_name='Gustavsson', email='markus@example.com', password_hash='password2'),
            ]
            db.add_all(users)
            db.commit()

        #User Profile Dummy Data
        if db.query(UserProfile).count() == 0:
            # Get exercise types
            exercise_types = db.query(ExerciseType).limit(4).all()
            
            # Now create user profiles with proper relationships
            user_profiles = [
                UserProfile(
                    user_id=1, 
                    level='beginner', 
                    liked_exercise_types=exercise_types[:2], 
                    disliked_exercise_types=exercise_types[2:] if len(exercise_types) >= 4 else [], 
                    gender_id=1,
                    age=20,
                    height=180,
                    weight=70
                ),
                UserProfile(
                    user_id=2, 
                    level='intermediate', 
                    liked_exercise_types=exercise_types[:2], 
                    disliked_exercise_types=[], 
                    gender_id=2,
                    age=30,
                    height=180,
                    weight=70
                ),
                ]
            db.add_all(user_profiles)
            db.commit()

        # Add Workout Dummy Data
        if db.query(Workout).count() == 0:
            # First get some exercises to ensure they exist
            exercises = db.query(Exercise).limit(4).all()
            if not exercises:
                print("No exercises found in database")
                return

            # Create workouts
            workouts = [
                Workout(
                    name="Monday Upper Body",
                    user_id=1,
                    active=True
                ),
                Workout(
                    name="Wednesday Lower Body",
                    user_id=1,
                    active=True
                )
            ]
            db.add_all(workouts)
            db.commit()  # Commit to get workout IDs

            # Add exercises to workouts with association data
            for i, workout in enumerate(workouts):
                print(f"Adding exercises to workout {workout.id}")  # Debug print
                
                # First exercise in workout
                stmt1 = workout_exercise_association.insert().values(
                    workout_id=workout.id,
                    exercise_id=exercises[i*2].id,
                    sets=3,
                    reps=12,
                    weight=50,
                    notes="Focus on form",
                    completed=False
                )
                db.execute(stmt1)
                
                # Second exercise in workout
                stmt2 = workout_exercise_association.insert().values(
                    workout_id=workout.id,
                    exercise_id=exercises[i*2 + 1].id,
                    sets=4,
                    reps=10,
                    weight=40,
                    notes="Increase weight next time",
                    completed=False
                )
                db.execute(stmt2)
                
                # Add exercises to the workout's exercises relationship
                workout.exercises.extend([exercises[i*2], exercises[i*2 + 1]])
            
            db.commit()
            print("Workouts and exercises added successfully")  # Debug print

    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()