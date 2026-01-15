from flask import Blueprint, request, jsonify
from http import HTTPStatus

from app.database import SessionLocal
from app.services.class_session_service import ClassSessionService
from app.services.enrollment_service import EnrollmentService
from app.schemas.class_session_schema import ClassSessionCreate, ClassSessionResponse

class_bp = Blueprint('class_bp', __name__)


# =========================================================================
# CLASS MANAGEMENT
# =========================================================================

# POST /api/classes - Create a new class session
@class_bp.route('', methods=['POST'])
def create_class():
    """Create a new class session in the schedule"""
    db = SessionLocal()
    try:
        data = request.get_json()
        class_dto = ClassSessionCreate(**data)

        service = ClassSessionService(db)
        new_class = service.create_class_session(class_dto)

        return jsonify(ClassSessionResponse.model_validate(new_class).model_dump()), HTTPStatus.CREATED
    finally:
        db.close()


# =========================================================================
# ENROLLMENT & PARTICIPANTS
# =========================================================================

# POST /api/classes/{id}/enroll - Enroll a member
@class_bp.route('/<int:class_id>/enroll', methods=['POST'])
def enroll_member(class_id):
    """Enroll a member to a class (or add to waitlist)"""
    db = SessionLocal()
    try:
        # Expecting {"member_id": 123} in the body
        data = request.get_json()
        member_id = data.get('member_id')

        if not member_id:
            return jsonify({"error": "member_id is required"}), HTTPStatus.BAD_REQUEST

        service = EnrollmentService(db)
        result = service.register_to_class(member_id, class_id)

        # Result contains status (REGISTERED/WAITLIST)
        return jsonify(result), HTTPStatus.CREATED
    finally:
        db.close()


# POST /api/classes/{id}/cancel - Cancel enrollment
@class_bp.route('/<int:class_id>/cancel', methods=['POST'])
def cancel_enrollment(class_id):
    """Cancel enrollment for a member"""
    db = SessionLocal()
    try:
        # Expecting {"member_id": 123} in the body
        data = request.get_json()
        member_id = data.get('member_id')

        if not member_id:
            return jsonify({"error": "member_id is required"}), HTTPStatus.BAD_REQUEST

        service = EnrollmentService(db)

        # We need to find the enrollment ID first based on member and class
        # (Assuming the repository has this method, or we use the repo directly)
        repo = service.enrollment_repo
        enrollment = repo.get_by_member_and_class(member_id, class_id)

        if not enrollment:
            return jsonify({"error": "Enrollment not found"}), HTTPStatus.NOT_FOUND

        # Now cancel using the ID
        result = service.cancel_registration(enrollment.id)

        return jsonify(result), HTTPStatus.OK
    finally:
        db.close()


# GET /api/classes/{id}/participants - Get list
@class_bp.route('/<int:class_id>/participants', methods=['GET'])
def get_participants(class_id):
    """List participants and waitlist"""
    db = SessionLocal()
    try:
        service = EnrollmentService(db)
        # Using the method we defined in EnrollmentService
        # If it's missing, use get_waiting_list or similar logic
        result = service.get_class_participants(class_id)

        return jsonify(result), HTTPStatus.OK
    finally:
        db.close()