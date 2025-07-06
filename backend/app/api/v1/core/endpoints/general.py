from app.api.v1.core.models import (
    User,
    Gender,
    UserProfile,
    Exercise,
    Source,
    Workout,
    Token,
    ExerciseType,
    ExerciseType,
    saved_exercises_association,
    workout_exercise_association,
    ExercisePerformance,
)
from app.api.v1.core.schemas import (
    UserRegisterSchema,
    ExerciseComplete,
    TokenSchema,
    UserProfileBase,
    CreateCustomExercise,
    TokenSchema,
    UserUpdate,
    UserProfileUpdate,
    ExerciseUpdate,
    ExerciseTypeIds,
    ExerciseTypeBase,
    WorkoutBase,
    UserOutSchema,
    ExerciseResponse,
    PaginatedExerciseResponse,
    FilterOptions,
    PasswordChangeRequest,
)
from app.db_setup import get_db
from fastapi import APIRouter, Depends, HTTPException, status, Response, Query
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import select, delete, and_, or_, func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, joinedload
from typing import Annotated, Optional, List
from pydantic import ValidationError
from app.security import hash_password, verify_password, create_database_token, get_current_token
import re
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

router = APIRouter(tags=["general"], prefix="/api")

# TODO fix endpoint links
# TODO Add validation to create_exercise, disabled users etc


@router.get("/users", response_model=list[UserOutSchema])
def list_users(db: Session = Depends(get_db)):
    """List all users with their profiles and exercise interactions"""
    users = db.scalars(select(User).options(joinedload(User.profile))).all()
    return users


@router.get("/users/{user_id}", response_model=UserOutSchema)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get detailed user information"""
    user = db.scalars(
        select(User)
        .where(User.id == user_id)
        .options(
            joinedload(User.profile),
        )
    ).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Exercise endpoints


@router.post("/exercises", response_model=ExerciseComplete, status_code=status.HTTP_201_CREATED)
def create_exercise(exercise: CreateCustomExercise, db: Session = Depends(get_db)):
    """Create a new exercise"""
    db_exercise = Exercise(**exercise.model_dump())
    db.add(db_exercise)
    db.commit()
    db.refresh(db_exercise)

    return db_exercise


# @router.get("/exercises", response_model=list[ExerciseComplete])
# def list_exercises(db: Session = Depends(get_db)):
#     """List all exercises"""
#     exercises = db.scalars(
#         select(Exercise).options(joinedload(Exercise.source))
#         .head(10))  # TODO Remove .head(10) before production
#     return exercises


# @router.get("/exercises/{exercise_id}", response_model=ExerciseComplete)
# def get_exercise(exercise_id: int, db: Session = Depends(get_db)):
#     """Get detailed exercise information"""
#     exercise = db.scalars(
#         select(Exercise)
#         .where(Exercise.id == exercise_id)
#         .options(joinedload(Exercise.source))
#     ).first()
#     if not exercise:
#         raise HTTPException(status_code=404, detail="Exercise not found")
#     return exercise


@router.get("/exercises", response_model=PaginatedExerciseResponse)
async def list_exercises(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    type: Optional[str] = None,
    body_part: Optional[str] = None,
    equipment: Optional[str] = None,
    level: Optional[str] = None,
    main_muscle: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Get paginated exercises with filtering options.
    """
    # Build the base query
    query = select(Exercise).options(joinedload(Exercise.source))
    
    # Apply filters if provided
    if type:
        query = query.where(Exercise.type == type)
    if body_part:
        query = query.where(Exercise.body_part == body_part)
    if equipment:
        query = query.where(Exercise.equipment == equipment)
    if level:
        query = query.where(Exercise.level == level)
    if main_muscle:
        query = query.where(Exercise.main_muscle == main_muscle)
    if search:
        search_term = f"%{search}%"
        query = query.where(
            (Exercise.title.ilike(search_term)) | 
            (Exercise.description.ilike(search_term))
        )
    
    # Count total matching exercises for pagination
    count_query = select(func.count()).select_from(query.subquery())
    total_result = db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    # Execute the paginated query
    result = db.execute(query)
    exercises = result.scalars().all()
    
    # Calculate total pages
    total_pages = (total + page_size - 1) // page_size
    
    # Format the response
    exercise_list = []
    for exercise in exercises:
        exercise_data = {
            "id": exercise.id,
            "title": exercise.title,
            "type": exercise.type,
            "body_part": exercise.body_part,
            "equipment": exercise.equipment,
            "level": exercise.level,
            "description": exercise.description,
            "main_muscle": exercise.main_muscle,
            "secondary_muscles": exercise.secondary_muscles,
            "baseline_reps": exercise.baseline_reps,
            "baseline_sets": exercise.baseline_sets,
            "baseline_weight": exercise.baseline_weight,
            "baseline_duration": exercise.baseline_duration,
            "baseline_distance": exercise.baseline_distance,
            "instructions": exercise.instructions,
            "source_id": exercise.source_id,
            "source_name": exercise.source.name if exercise.source else None
        }
        exercise_list.append(exercise_data)
    
    return {
        "items": exercise_list,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }

@router.get("/exercises/filter-options", response_model=FilterOptions)
async def get_filter_options(db: AsyncSession = Depends(get_db)):
    """
    Get all available filter options for the exercise filters.
    """
    # Query distinct values for filter dropdowns
    types_query = select(Exercise.type).distinct().where(Exercise.type.is_not(None))
    body_parts_query = select(Exercise.body_part).distinct().where(Exercise.body_part.is_not(None))
    equipment_query = select(Exercise.equipment).distinct().where(Exercise.equipment.is_not(None))
    levels_query = select(Exercise.level).distinct().where(Exercise.level.is_not(None))
    main_muscles_query = select(Exercise.main_muscle).distinct().where(Exercise.main_muscle.is_not(None))
    
    # Execute the queries
    types_result = db.execute(types_query)
    body_parts_result = db.execute(body_parts_query)
    equipment_result = db.execute(equipment_query)
    levels_result = db.execute(levels_query)
    main_muscles_result = db.execute(main_muscles_query)
    
    # Extract and sort the values
    types = sorted([row[0] for row in types_result])
    body_parts = sorted([row[0] for row in body_parts_result])
    equipment = sorted([row[0] for row in equipment_result])
    levels = sorted([row[0] for row in levels_result])
    main_muscles = sorted([row[0] for row in main_muscles_result])
    
    return {
        "types": types,
        "body_parts": body_parts,
        "equipment": equipment,
        "levels": levels,
        "main_muscles": main_muscles
    }
# todo source_id måste vara 1 så vi inte får med custom exercises
@router.get("/exercises/{exercise_id}", response_model=ExerciseResponse)
async def get_exercise(exercise_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get a specific exercise by ID.
    """
    query = select(Exercise).where(Exercise.id == exercise_id).options(joinedload(Exercise.source))
    result = db.execute(query)
    exercise = result.scalar_one_or_none()
    
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")
    
    exercise_data = {
        "id": exercise.id,
        "title": exercise.title,
        "type": exercise.type,
        "body_part": exercise.body_part,
        "equipment": exercise.equipment,
        "level": exercise.level,
        "description": exercise.description,
        "main_muscle": exercise.main_muscle,
        "secondary_muscles": exercise.secondary_muscles,
        "baseline_reps": exercise.baseline_reps,
        "baseline_sets": exercise.baseline_sets,
        "baseline_weight": exercise.baseline_weight,
        "baseline_duration": exercise.baseline_duration,
        "baseline_distance": exercise.baseline_distance,
        "instructions": exercise.instructions,
        "source_id": exercise.source_id,
        "source_name": exercise.source.name if exercise.source else None
    }
    
    return exercise_data

@router.get("/saved-exercises/{user_id}", response_model=list[ExerciseComplete])
def get_saved_exercises(user_id: int, db: Session = Depends(get_db)):
    """Get all saved exercises for a user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.saved_exercises


@router.post("/saved-exercises/{user_id}/{exercise_id}", response_model=ExerciseComplete)
def save_exercise(user_id: int, exercise_id: int, db: Session = Depends(get_db)):
    """Save an exercise for a user"""
    user = db.query(User).filter(User.id == user_id).first()

    if user.disabled:
        raise HTTPException(status_code=400, detail="User is disabled")
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    exercise = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")
    if exercise in user.saved_exercises:
        raise HTTPException(status_code=400, detail="Exercise already saved")
    user.saved_exercises.append(exercise)

    user.saved_exercises.append(exercise)
    db.commit()
    return exercise


@router.delete("/saved-exercises/{user_id}/{exercise_id}", response_model=ExerciseComplete)
def unsave_exercise(user_id: int, exercise_id: int, db: Session = Depends(get_db)):
    """Unsave an exercise for a user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    exercise = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")
    if exercise not in user.saved_exercises:
        raise HTTPException(status_code=400, detail="Exercise not saved")

    user.saved_exercises.remove(exercise)
    db.commit()
    return exercise


# Profile endpoints
@router.post("/profiles", response_model=UserProfileBase, status_code=status.HTTP_201_CREATED)
def create_profile(profile: UserProfileBase, db: Session = Depends(get_db)):
    """Create a user profile"""
    try:
        db_profile = UserProfile(**profile.model_dump())
        db.add(db_profile)
        db.commit()
        db.refresh(db_profile)
        return db_profile
    except IntegrityError:
        raise HTTPException(
            status_code=400, detail="Profile already exists for this user")


@router.get("/profiles/{user_id}", response_model=UserProfileBase)
def get_profile(user_id: int, db: Session = Depends(get_db)):
    """Get user profile information"""
    profile = db.scalars(
        select(UserProfile)
        .where(UserProfile.user_id == user_id)
        .options(
            joinedload(UserProfile.user),
            joinedload(UserProfile.gender),
            joinedload(UserProfile.liked_exercise_types),
            joinedload(UserProfile.disliked_exercise_types)
        )
    ).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.put("/profiles/{user_id}", response_model=UserProfileBase)
def update_profile(
    user_id: int,
    profile_update: UserProfileUpdate,
    db: Session = Depends(get_db)
):
    """Update user profile information"""
    # Find the profile
    profile = db.scalars(
        select(UserProfile)
        .where(UserProfile.user_id == user_id)
        .options(
            joinedload(UserProfile.liked_exercise_types),
            joinedload(UserProfile.disliked_exercise_types)
        )
    ).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    # Update simple fields
    update_data = profile_update.model_dump(exclude_unset=True)

    # Handle exercise type relationships separately
    liked_type_ids = update_data.pop("liked_exercise_type_ids", None)
    disliked_type_ids = update_data.pop("disliked_exercise_type_ids", None)

    # Update the remaining fields
    for key, value in update_data.items():
        setattr(profile, key, value)

    # Update liked exercise types if provided
    if liked_type_ids is not None:
        # Clear current relationships
        profile.liked_exercise_types = []

        # Add new relationships
        if liked_type_ids:
            exercise_types = db.scalars(
                select(ExerciseType).where(ExerciseType.id.in_(liked_type_ids))
            ).all()
            profile.liked_exercise_types.extend(exercise_types)

    # Update disliked exercise types if provided
    if disliked_type_ids is not None:
        # Clear current relationships
        profile.disliked_exercise_types = []

        # Add new relationships
        if disliked_type_ids:
            exercise_types = db.scalars(
                select(ExerciseType).where(
                    ExerciseType.id.in_(disliked_type_ids))
            ).all()
            profile.disliked_exercise_types.extend(exercise_types)

    try:
        db.commit()
        # Refresh to get updated relationships
        db.refresh(profile)
        return profile
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")

# @router.post("/liked-types", response_model=LikedTypes, status_code=status.HTTP_201_CREATED)
# def create_liked(profile: LikedTypes, db: Session = Depends(get_db)):
#     """Create a liked type of exercise"""
#     try:
#         db_profile = UserProfile(**profile.model_dump())
#         db.add(db_profile)
#         db.commit()
#         db.refresh(db_profile)
#         return db_profile
#     except IntegrityError:
#         raise HTTPException(status_code=400, detail="Profile already exists for this user")

# AI Exercise endpoints
# @router.post("/ai-exercises", response_model=AIExerciseSchema)
# def create_ai_exercise(exercise: AIExerciseSchema, db: Session = Depends(get_db)):
#     """Create an AI-generated exercise"""
#     db_exercise = AIExercise(**exercise.model_dump(exclude={"id", "user"}))
#     db.add(db_exercise)
#     db.commit()
#     db.refresh(db_exercise)
#     return db_exercise

# @router.get("/users/{user_id}/ai-exercises", response_model=list[AIExerciseSchema])
# def get_user_ai_exercises(user_id: int, db: Session = Depends(get_db)):
#     """Get all AI exercises for a user"""
#     exercises = db.scalars(
#         select(AIExercise)
#         .where(AIExercise.generated_by_user_id == user_id)
#         .options(joinedload(AIExercise.user))
#     ).all()
#     return exercises

# Token endpoints

@router.get("/genders")
def list_genders(db: Session = Depends(get_db)):
    """List all genders"""
    genders = db.scalars(select(Gender)).all()
    return genders

@router.post("/user", status_code=status.HTTP_201_CREATED)
def register_user(
    user: UserRegisterSchema, db: Session = Depends(get_db)
) -> UserRegisterSchema:
    try:
        # TODO ADD VALIDATION TO CREATION OF PASSWORD
        password_hash = hash_password(user.password_hash)
        # We exclude password from the validated pydantic model since the field/column is called hashed_password, we add that manually
        new_user = User(
            **user.model_dump(exclude={"password_hash"}), password_hash=password_hash
        )
        db.add(new_user)
        db.commit()
        return new_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Email already exists")


@router.post("/token")
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(get_db),
) -> TokenSchema:
    user = (
        db.execute(
            select(User).where(User.email == form_data.username),
        )
        .scalars()
        .first()
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User does not exist",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if user.disabled:
        raise HTTPException(status_code=400, detail="User is disabled")
    
    if not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Passwords do not match",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_database_token(user_id=user.id, db=db)
    return {
        "access_token": access_token.token, 
        "token_type": "bearer",
        "user_id": user.id
    }


@router.delete("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    current_token: Token = Depends(get_current_token),
    db: Session = Depends(get_db),
):
    try:
        # Check if the token exists before attempting to delete
        existing_token = db.query(Token).filter(
            Token.token == current_token.token).first()

        if not existing_token:
            # If the token doesn't exist, raise an HTTPException
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )

        # Delete the token
        db.execute(delete(Token).where(Token.token == current_token.token))
        db.commit()

        return Response(status_code=status.HTTP_204_NO_CONTENT)

    except Exception as e:
        # Rollback the transaction in case of any error
        db.rollback()
        # Log the error (replace with your logging mechanism)
        print(f"Logout error: {str(e)}")

        # Raise an unauthorized exception
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Logout failed"
        )


def create_user_with_profile(
    user: UserRegisterSchema,
    db: Session
) -> User:
    try:
        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?/\"\'"

        password = user.password_hash
        # TODO ADD VALIDATION TO CREATION OF PASSWORD
        if password == "":
            raise HTTPException(
                status_code=400, detail="Password cannot be empty")
        if len(password) < 8:
            raise HTTPException(
                status_code=400, detail="Password must be at least 8 characters long")
        if not any(char.isupper() for char in password):
            raise HTTPException(
                status_code=400, detail="Password must contain at least one uppercase letter")
        if not any(char in special_chars for char in password):
            raise HTTPException(
                status_code=400, detail="Password must contain at least one special character")
        if not any(char.islower() for char in password):
            raise HTTPException(
                status_code=400, detail="Password must contain at least one lowercase letter")
        if user.email == "":
            raise HTTPException(
                status_code=400, detail="Email cannot be empty")
        if user.first_name == "":
            raise HTTPException(
                status_code=400, detail="First name cannot be empty")
        if user.last_name == "":
            raise HTTPException(
                status_code=400, detail="Last name cannot be empty")
        # Hash password and create user
        password_hash = hash_password(user.password_hash)
        new_user = User(
            **user.model_dump(exclude={"password_hash"}),
            password_hash=password_hash
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        # Create profile
        db_profile = UserProfile(
            user_id=new_user.id,
            # Add other profile creation logic here
        )
        db.add(db_profile)
        db.commit()
        db.refresh(db_profile)

        return new_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="User creation failed")

# In your router


@router.post("/user2", status_code=status.HTTP_201_CREATED)
def register_user(
    user: UserRegisterSchema,
    db: Session = Depends(get_db)
) -> UserOutSchema:
    return create_user_with_profile(user, db)

# Exercise Type endpoints


@router.get("/exercise-types")
def list_exercise_types(db: Session = Depends(get_db)):
    """List all exercise types"""
    exercise_types = db.scalars(select(ExerciseType)).all()
    return exercise_types


@router.get("/user/{user_id}/workouts")
def list_user_workouts(user_id: int, db: Session = Depends(get_db)):
    """List all workouts for a user"""
    workouts_with_exercises = db.scalars(select(Workout).where(
        Workout.user_id == user_id).options(joinedload(Workout.exercises))).unique().all()
    return workouts_with_exercises


@router.post("/user/{user_id}/workouts")
def create_workout(user_id: int, workout: WorkoutBase, db: Session = Depends(get_db)):
    """Create a new workout for a user"""
    workout = Workout(name=workout.name, user_id=user_id)
    db.add(workout)
    db.commit()
    db.refresh(workout)
    return workout


@router.put("/user/{user_id}/workouts/{workout_id}")
def add_exercise_to_workout(user_id: int, workout_id: int, exercise_data: dict, db: Session = Depends(get_db)):
    """Add an exercise to a workout"""
    workout = db.query(Workout).filter(
        and_(
            Workout.id == workout_id,
            Workout.user_id == user_id
        )
    ).first()
    exercise = db.query(Exercise).filter(Exercise.id == exercise_data["exercise_id"]).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")
    workout.exercises.append(exercise)
    db.commit()
    db.refresh(workout)
    return workout


@router.delete("/user/{user_id}/workouts/{workout_id}")
def delete_workout(user_id: int, workout_id: int, db: Session = Depends(get_db)):
    """Delete a workout for a user"""
    workout = db.query(Workout).filter(
        and_(
            Workout.id == workout_id,
            Workout.user_id == user_id
        )
    ).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    try:
        # First delete any associated performances
        db.query(ExercisePerformance).filter(
            ExercisePerformance.workout_id == workout_id
        ).delete()
        
        # Then delete the workout
        db.delete(workout)
        db.commit()
        return {"message": "Workout deleted successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting workout: {str(e)}")


@router.get("/user/{user_id}/workouts/{workout_id}")
def get_workout(user_id: int, workout_id: int, db: Session = Depends(get_db)):
    """Get a workout for a user with exercise details"""
    # First get the workout
    workout = (
        db.query(Workout)
        .filter(
            and_(
                Workout.id == workout_id,
                Workout.user_id == user_id
            )
        )
        .first()
    )
    
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    result = {
        "id": workout.id,
        "name": workout.name,
        "active": workout.active,
        "exercises": []
    }
    
    # Get exercises with their full data
    exercises = (
        db.query(Exercise)
        .join(workout_exercise_association)
        .filter(workout_exercise_association.c.workout_id == workout_id)
        .all()
    )
    
    for exercise in exercises:
        # Get the association data
        association_data = (
            db.query(workout_exercise_association)
            .filter(
                and_(
                    workout_exercise_association.c.workout_id == workout_id,
                    workout_exercise_association.c.exercise_id == exercise.id
                )
            )
            .first()
        )
        
        exercise_data = {
            "id": exercise.id,
            "title": exercise.title,
            "description": exercise.description,
            "type": exercise.type,
            "source_id": exercise.source_id,
            "equipment": exercise.equipment,
            "body_part": exercise.body_part,
            "level": exercise.level,
            # Add association data
            "sets": association_data.sets if association_data else None,
            "reps": association_data.reps if association_data else None,
            "weight": association_data.weight if association_data else None,
            "duration": association_data.duration if association_data else None,
            "distance": association_data.distance if association_data else None,
            "notes": association_data.notes if association_data else None,
            "completed": association_data.completed if association_data else False,
        }
        result["exercises"].append(exercise_data)
    
    return result


@router.get("/search-exercises", response_model=list[ExerciseComplete])
def search_exercises(query: Optional[str] = None,
                     type: Optional[str] = None,
                     body_part: Optional[str] = None,
                     include_equipment: Optional[bool] = None,
                     level: Optional[str] = None,
                     db: Session = Depends(get_db)):
    exercise_query = select(Exercise)

    filters = []

    if query:
        filters.append(Exercise.title.like("%" + query + "%"))

    if type:
        filters.append(Exercise.type == type)

    if body_part:
        filters.append(Exercise.body_part == body_part)

    if include_equipment == False:
        filters.append(or_(Exercise.equipment.is_(None), Exercise.equipment.like(
            "%Body Only%"), Exercise.equipment.like("%Bodyweight%")))

    if level:
        filters.append(Exercise.level == level)

    if filters:
        exercise_query = exercise_query.where(and_(*filters))

    exercises = db.scalars(exercise_query)
    return exercises


@router.post("/profiles/{user_id}/liked-types", response_model=UserProfileBase)
def add_liked_exercise_types(
    user_id: int,
    type_ids: ExerciseTypeIds,
    db: Session = Depends(get_db)
):
    """Add exercise types to user's liked list"""
    # Find the profile
    profile = db.scalars(
        select(UserProfile)
        .where(UserProfile.user_id == user_id)
        .options(
            joinedload(UserProfile.liked_exercise_types),
            joinedload(UserProfile.disliked_exercise_types)
        )
    ).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    # Find the exercise types
    exercise_types = db.scalars(
        select(ExerciseType).where(
            ExerciseType.id.in_(type_ids.exercise_type_ids))
    ).all()

    # Check if all requested types exist
    if len(exercise_types) != len(type_ids.exercise_type_ids):
        raise HTTPException(
            status_code=404, detail="One or more exercise types not found")

    # Add to liked types (avoid duplicates)
    current_ids = {et.id for et in profile.liked_exercise_types}
    for et in exercise_types:
        if et.id not in current_ids:
            profile.liked_exercise_types.append(et)

    try:
        db.commit()
        db.refresh(profile)
        return profile
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")

# Endpoints for managing disliked exercise types


@router.post("/profiles/{user_id}/disliked-types", response_model=UserProfileBase)
def add_disliked_exercise_types(
    user_id: int,
    type_ids: ExerciseTypeIds,
    db: Session = Depends(get_db)
):
    """Add exercise types to user's disliked list"""
    # Find the profile
    profile = db.scalars(
        select(UserProfile)
        .where(UserProfile.user_id == user_id)
        .options(
            joinedload(UserProfile.liked_exercise_types),
            joinedload(UserProfile.disliked_exercise_types)
        )
    ).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    # Find the exercise types
    exercise_types = db.scalars(
        select(ExerciseType).where(
            ExerciseType.id.in_(type_ids.exercise_type_ids))
    ).all()

    # Check if all requested types exist
    if len(exercise_types) != len(type_ids.exercise_type_ids):
        raise HTTPException(
            status_code=404, detail="One or more exercise types not found")

    # Add to disliked types (avoid duplicates)
    current_ids = {et.id for et in profile.disliked_exercise_types}
    for et in exercise_types:
        if et.id not in current_ids:
            profile.disliked_exercise_types.append(et)

    try:
        db.commit()
        db.refresh(profile)
        return profile
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")


@router.post("/exercises-type", response_model=ExerciseTypeBase, status_code=status.HTTP_201_CREATED)
def create_exercise_type(type: ExerciseTypeBase, db: Session = Depends(get_db)):
    """Create a new exercise type"""
    db_type = ExerciseType(**type.model_dump())
    db.add(db_type)
    db.commit()
    db.refresh(db_type)
    return db_type


@router.delete("/profiles/{user_id}/liked-types", response_model=UserProfileBase)
def remove_liked_exercise_types(
    user_id: int,
    type_ids: ExerciseTypeIds,
    db: Session = Depends(get_db)
):
    """Remove exercise types from user's liked list"""
    # Find the profile
    profile = db.scalars(
        select(UserProfile)
        .where(UserProfile.user_id == user_id)
        .options(
            joinedload(UserProfile.liked_exercise_types),
            joinedload(UserProfile.disliked_exercise_types)
        )
    ).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    # Find exercise types to remove
    to_remove = [
        et for et in profile.liked_exercise_types if et.id in type_ids.exercise_type_ids]

    # Remove from the relationship
    for et in to_remove:
        profile.liked_exercise_types.remove(et)

    try:
        db.commit()
        db.refresh(profile)
        return profile
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")


@router.delete("/profiles/{user_id}/disliked-types", response_model=UserProfileBase)
def remove_disliked_exercise_types(
    user_id: int,
    type_ids: ExerciseTypeIds,
    db: Session = Depends(get_db)
):
    """Remove exercise types from user's disliked list"""
    # Find the profile
    profile = db.scalars(
        select(UserProfile)
        .where(UserProfile.user_id == user_id)
        .options(
            joinedload(UserProfile.liked_exercise_types),
            joinedload(UserProfile.disliked_exercise_types)
        )
    ).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    # Find exercise types to remove
    to_remove = [
        et for et in profile.disliked_exercise_types if et.id in type_ids.exercise_type_ids]

    # Remove from the relationship
    for et in to_remove:
        profile.disliked_exercise_types.remove(et)

    try:
        db.commit()
        db.refresh(profile)
        return profile
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Database error: {str(e)}")


@router.patch("/user/{user_id}/workouts/{workout_id}/exercises/{exercise_id}")
def update_workout_exercise(
    user_id: int,
    workout_id: int,
    exercise_id: int,
    updates: dict,
    db: Session = Depends(get_db)
):
    """Update exercise metrics for a specific workout"""
    # Verify workout belongs to user
    workout = db.query(Workout).filter(
        and_(
            Workout.id == workout_id,
            Workout.user_id == user_id
        )
    ).first()
    
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    # Update association table
    result = db.execute(
        workout_exercise_association.update()
        .where(
            and_(
                workout_exercise_association.c.workout_id == workout_id,
                workout_exercise_association.c.exercise_id == exercise_id
            )
        )
        .values(**updates)
    )
    
    if result.rowcount == 0:
        # If no rows were updated, create new association
        db.execute(
            workout_exercise_association.insert().values(
                workout_id=workout_id,
                exercise_id=exercise_id,
                **updates
            )
        )
    
    # If the exercise is being marked as completed, save the performance
    if updates.get('completed') is True:
        # Get current exercise data
        exercise_data = db.query(workout_exercise_association).filter(
            and_(
                workout_exercise_association.c.workout_id == workout_id,
                workout_exercise_association.c.exercise_id == exercise_id
            )
        ).first()
        
        # Create performance record
        performance = ExercisePerformance(
            exercise_id=exercise_id,
            workout_id=workout_id,
            user_id=user_id,
            sets=exercise_data.sets,
            reps=exercise_data.reps,
            weight=exercise_data.weight,
            duration=exercise_data.duration,
            distance=exercise_data.distance,
            notes=exercise_data.notes
        )
        db.add(performance)
    
    db.commit()
    
    # Return updated data
    updated_data = db.query(workout_exercise_association).filter(
        and_(
            workout_exercise_association.c.workout_id == workout_id,
            workout_exercise_association.c.exercise_id == exercise_id
        )
    ).first()
    
    return {
        "exercise_id": exercise_id,
        "workout_id": workout_id,
        **{k: getattr(updated_data, k) for k in updates.keys()}
    }

@router.get("/user/{user_id}/exercises/{exercise_id}/performance")
def get_exercise_performance_history(
    user_id: int,
    exercise_id: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get performance history for a specific exercise"""
    performances = (
        db.query(ExercisePerformance)
        .filter(
            and_(
                ExercisePerformance.user_id == user_id,
                ExercisePerformance.exercise_id == exercise_id
            )
        )
        .order_by(ExercisePerformance.performed_at.desc())
        .limit(limit)
        .all()
    )
    
    return performances

@router.delete("/user/{user_id}/workouts/{workout_id}/exercises/{exercise_id}")
def remove_exercise_from_workout(
    user_id: int,
    workout_id: int,
    exercise_id: int,
    db: Session = Depends(get_db)
):
    """Remove an exercise from a workout"""
    try:
        # Verify workout belongs to user
        workout = db.query(Workout).filter(
            and_(
                Workout.id == workout_id,
                Workout.user_id == user_id
            )
        ).first()
        
        if not workout:
            raise HTTPException(status_code=404, detail="Workout not found")

        # Delete the association
        result = db.execute(
            workout_exercise_association.delete().where(
                and_(
                    workout_exercise_association.c.workout_id == workout_id,
                    workout_exercise_association.c.exercise_id == exercise_id
                )
            )
        )
        
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Exercise not found in workout")
        
        db.commit()
        return {"message": "Exercise removed from workout"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/user/{user_id}/workouts/{workout_id}/start")
def start_workout(user_id: int, workout_id: int, db: Session = Depends(get_db)):
    """Start a workout by setting the start time"""
    # Verify workout belongs to user
    workout = db.query(Workout).filter(
        and_(
            Workout.id == workout_id,
            Workout.user_id == user_id
        )
    ).first()
    
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    # Set start time to current time
    workout.start_time = datetime.utcnow()
    db.commit()
    db.refresh(workout)
    
    return workout

@router.post("/user/{user_id}/workouts/{workout_id}/end")
def end_workout(user_id: int, workout_id: int, db: Session = Depends(get_db)):
    """End a workout by setting the end time and calculating duration"""
    # Verify workout belongs to user
    workout = db.query(Workout).filter(
        and_(
            Workout.id == workout_id,
            Workout.user_id == user_id
        )
    ).first()
    
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    if not workout.start_time:
        raise HTTPException(status_code=400, detail="Workout has not been started")
    
    # Set end time to current time
    workout.end_time = datetime.utcnow()
    
    # Calculate duration in minutes
    duration = int((workout.end_time - workout.start_time).total_seconds() / 60)
    workout.duration = duration
    
    db.commit()
    db.refresh(workout)
    
    return workout


@router.get("/user/{user_id}/ai_generated_exercises")
def get_ai_generated_exercises(user_id: int, db: Session = Depends(get_db)):
    """Get all AI-generated exercises for a user"""
    exercises = db.query(Exercise).filter(
        Exercise.source_id == 3,
        Exercise.created_by_user_id == user_id
    ).all()
    return exercises


@router.get("/user/{user_id}/ai_exercises")
def get_ai_exercises(user_id: int, db: Session = Depends(get_db)):
    """Get all AI exercises (both tailored and generated) for a user"""
    exercises = db.query(Exercise).filter(
        Exercise.created_by_user_id == user_id,
        or_(
            Exercise.source_id == 2,  # AI tailored exercises
            Exercise.source_id == 3   # AI generated exercises
        )
    ).all()
    return exercises

@router.post("/user/change-password", status_code=status.HTTP_200_OK)
def change_password(
    password_data: PasswordChangeRequest,
    db: Session = Depends(get_db)
):
    """Change a user's password"""
    # Find the user
    user = db.query(User).filter(User.id == password_data.user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Verify current password
    if not verify_password(password_data.current_password, user.password_hash):
        raise HTTPException(status_code=401, detail="Current password is incorrect")
    
    # Validate new password
    special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?/\"\'"
    
    if password_data.new_password == "":
        raise HTTPException(status_code=400, detail="Password cannot be empty")
    if len(password_data.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long")
    if not any(char.isupper() for char in password_data.new_password):
        raise HTTPException(status_code=400, detail="Password must contain at least one uppercase letter")
    if not any(char in special_chars for char in password_data.new_password):
        raise HTTPException(status_code=400, detail="Password must contain at least one special character")
    if not any(char.islower() for char in password_data.new_password):
        raise HTTPException(status_code=400, detail="Password must contain at least one lowercase letter")
    
    # Hash and update password
    password_hash = hash_password(password_data.new_password)
    user.password_hash = password_hash
    
    try:
        db.commit()
        return {"message": "Password changed successfully"}
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/exercises/{exercise_id}/saved")
def check_exercise_saved(exercise_id: int, db: Session = Depends(get_db)):
    """Check if an exercise is saved by a user (hardcoded to user_id 1 for now)"""
    user_id = 1  # Hardcoded for now, should be from authentication
    
    # Find the user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if exercise is in saved_exercises
    exercise = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")
    
    is_saved = exercise in user.saved_exercises
    
    return {"saved": is_saved}

