from flask import Blueprint, request, jsonify
from http import HTTPStatus

from app.database import SessionLocal
from app.services.member_service import MemberService
from app.services.workout_plan_service import WorkoutPlanService
from app.services.subscription_service import SubscriptionService

from app.schemas.member_schema import MemberCreate, MemberUpdate, MemberResponse
from app.schemas.workout_plan_schema import WorkoutPlanCreate, WorkoutPlanResponse
from app.schemas.subscription_schema import SubscriptionCreate, SubscriptionResponse
from app.models.member import Member

# Define Blueprint
member_bp = Blueprint('member_bp', __name__)


# =========================================================================
# MEMBER MANAGEMENT
# =========================================================================

# GET /api/members
@member_bp.route('', methods=['GET'])
def get_all_members():
    """Fetch all members"""
    db = SessionLocal()
    try:
        # Fetch directly from DB (or use a Service method if created)
        members = db.query(Member).all()

        # Convert to list of dicts using Pydantic
        members_list = [MemberResponse.model_validate(m).model_dump() for m in members]
        return jsonify(members_list), HTTPStatus.OK
    finally:
        db.close()


# POST /api/members
@member_bp.route('', methods=['POST'])
def create_member():
    """Create a new member"""
    db = SessionLocal()
    try:
        data = request.get_json()
        member_dto = MemberCreate(**data)

        service = MemberService(db)
        new_member = service.register_new_member(member_dto)

        return jsonify(MemberResponse.model_validate(new_member).model_dump()), HTTPStatus.CREATED
    finally:
        db.close()


# GET /api/members/{id}
@member_bp.route('/<int:member_id>', methods=['GET'])
def get_member(member_id):
    """Get specific member profile"""
    db = SessionLocal()
    try:
        service = MemberService(db)
        member = service.get_member_profile(member_id)

        return jsonify(MemberResponse.model_validate(member).model_dump()), HTTPStatus.OK
    finally:
        db.close()


# PUT /api/members/{id}
@member_bp.route('/<int:member_id>', methods=['PUT'])
def update_member(member_id):
    """Update member details"""
    db = SessionLocal()
    try:
        data = request.get_json()
        update_dto = MemberUpdate(**data)

        service = MemberService(db)
        updated_member = service.update_member_details(member_id, update_dto)

        return jsonify(MemberResponse.model_validate(updated_member).model_dump()), HTTPStatus.OK
    finally:
        db.close()


# =========================================================================
# CHECK-IN
# =========================================================================

# POST /api/members/{id}/checkin
@member_bp.route('/<int:member_id>/checkin', methods=['POST'])
def check_in(member_id):
    """Perform member check-in"""
    db = SessionLocal()
    try:
        service = MemberService(db)
        result = service.process_check_in(member_id)

        if result['status'] == "APPROVED":
            return jsonify(result), HTTPStatus.OK
        else:
            return jsonify(result), HTTPStatus.FORBIDDEN
    finally:
        db.close()


# =========================================================================
# WORKOUT PLANS (Nested Routes)
# =========================================================================

# POST /api/members/{id}/workout-plans
@member_bp.route('/<int:member_id>/workout-plans', methods=['POST'])
def create_workout_plan(member_id):
    """Create a workout plan for a member"""
    db = SessionLocal()
    try:
        data = request.get_json()

        # Validate input
        # Note: We assume the JSON contains 'trainer_id', 'frequency', etc.
        # We manually inject member_id into the data for validation if needed,
        # but the Service function takes member_id as an argument.
        plan_dto = WorkoutPlanCreate(member_id=member_id, **data)  # Ensure member_id is set

        service = WorkoutPlanService(db)
        new_plan = service.create_workout_plan(plan_dto)  # The service expects the DTO

        return jsonify(WorkoutPlanResponse.model_validate(new_plan).model_dump()), HTTPStatus.CREATED
    finally:
        db.close()


# GET /api/members/{id}/workout-plans/active
@member_bp.route('/<int:member_id>/workout-plans/active', methods=['GET'])
def get_active_workout_plan(member_id):
    """Get the member's current active plan"""
    db = SessionLocal()
    try:
        service = WorkoutPlanService(db)
        plan = service.get_member_active_plan(member_id)  # Fixed function name based on Service

        return jsonify(WorkoutPlanResponse.model_validate(plan).model_dump()), HTTPStatus.OK
    finally:
        db.close()


# =========================================================================
# SUBSCRIPTIONS (Nested Routes)
# =========================================================================

# POST /api/members/{id}/subscriptions
@member_bp.route('/<int:member_id>/subscriptions', methods=['POST'])
def create_member_subscription(member_id):
    """Assign a subscription to a member"""
    db = SessionLocal()
    try:
        data = request.get_json()
        data['member_id'] = member_id  # Inject ID from URL

        subscription_dto = SubscriptionCreate(**data)
        service = SubscriptionService(db)

        new_subscription = service.create_subscription(subscription_dto)

        return jsonify(SubscriptionResponse.model_validate(new_subscription).model_dump()), HTTPStatus.CREATED
    finally:
        db.close()


# GET /api/members/{id}/subscription-status
@member_bp.route('/<int:member_id>/subscription-status', methods=['GET'])
def get_subscription_status(member_id):
    """Get status (Active/Frozen/Expired)"""
    db = SessionLocal()
    try:
        service = SubscriptionService(db)
        status_data = service.get_member_subscription_status(member_id)
        return jsonify(status_data), HTTPStatus.OK
    finally:
        db.close()