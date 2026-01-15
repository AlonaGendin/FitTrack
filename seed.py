import sys
import os
from datetime import datetime, timedelta, date

# --- Path Setup ---
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(current_dir, 'Backend')
sys.path.append(backend_dir)

from app.database.db import SessionLocal, engine, Base

# Import Models
from app.models.member import Member, MemberStatus
from app.models.trainer import Trainer
from app.models.subscription import Subscription
from app.models.plan import Plan
from app.models.class_session import ClassSession
from app.models.enrollment import Enrollment
from app.models.workout_plan import WorkoutPlan
from app.models.workout_item import WorkoutItem
from app.models.exercise import Exercise, MuscleGroup

db = SessionLocal()


def reset_database():
    print("🗑️  Dropping all tables...")
    Base.metadata.drop_all(bind=engine)
    print("🏗️  Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database reset complete.")


def create_manual_data():
    print("--- Starting data seeding ---")

    # 1. Create Exercises
    # Using .value to avoid SQLite errors with Enums
    ex1 = Exercise(
        name="Bench Press",
        muscle_group=MuscleGroup.CHEST.value,  # .value is critical for SQLite
        description="Classic barbell chest press"
    )
    ex2 = Exercise(
        name="Squat",
        muscle_group=MuscleGroup.LEGS.value,  # .value is critical for SQLite
        description="Barbell or bodyweight squat"
    )

    db.add_all([ex1, ex2])
    db.commit()
    print("✅ Exercises created.")

    # 2. Create Plans
    plan1 = Plan(name="Monthly Standard", price=250.0, duration_days=30, max_entries=None)
    db.add(plan1)
    db.commit()

    # 3. Create Trainer
    trainer1 = Trainer(
        first_name="Danny", last_name="Trainer", email="dani@gym.com",
        phone_number="050-0000000", password="pass", specialization="Strength"
    )
    db.add(trainer1)
    db.commit()

    # 4. Create Member
    # Using .value for status
    member1 = Member(
        first_name="Avi", last_name="Cohen", email="avi@test.com", password="123",
        phone_number="052-1234567",
        status=MemberStatus.ACTIVE.value,  # .value is critical for SQLite
        created_at=datetime.now(), height=180, weight=80
    )
    db.add(member1)
    db.commit()
    print("✅ Member created.")

    # 5. Link: Create Subscription for Avi
    sub = Subscription(
        member_id=member1.id, plan_id=plan1.id,
        start_date=date.today(), end_date=date.today() + timedelta(days=30),
        status="ACTIVE", price_paid=250.0
    )
    db.add(sub)

    # 6. Link: Create Workout Plan for Avi
    w_plan = WorkoutPlan(
        name="Strength Starter", member_id=member1.id, trainer_id=trainer1.id,
        start_date=date.today(), is_active=True
    )
    db.add(w_plan)
    db.commit()  # Commit needed to generate ID

    # 7. Link: Add Item to Workout Plan
    item = WorkoutItem(
        plan_id=w_plan.id, exercise_id=ex1.id,
        order_index=1, sets=3, reps="10", weight_guideline="60kg"
    )
    db.add(item)
    db.commit()

    print("🚀 Seeding completed successfully!")


if __name__ == "__main__":
    try:
        reset_database()
        create_manual_data()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()