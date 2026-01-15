from flask import Blueprint, jsonify  # Import Flask utilities
from http import HTTPStatus  # Import HTTP status codes for responses

from app.database import SessionLocal  # Correct path to SessionLocal based on your project structure
from app.services.member_service import MemberService  # Import MemberService to handle check-in logic

# Define a separate Blueprint for Check-In functionality
checkin_bp = Blueprint('checkin', __name__)


@checkin_bp.route('/members/<int:member_id>/checkin', methods=['POST'])
def check_in(member_id):
    """
    Perform a member check-in.
    This endpoint uses the MemberService logic to:
    1. Verify if the member exists.
    2. Check subscription validity and member status (Banned/Frozen).
    3. Log the entry attempt in the database (EntryLog).
    """
    db = SessionLocal()  # Open a new database session
    try:
        service = MemberService(db)  # Initialize the service

        # We use the centralized 'process_check_in' method we built previously.
        # This method handles both eligibility checks and logging internally.
        result = service.process_check_in(member_id)

        # Determine the HTTP status based on the business logic result
        if result['status'] == "APPROVED":
            # 200 OK for successful entry
            return jsonify(result), HTTPStatus.OK
        else:
            # 403 Forbidden if the member is rejected (Banned, Frozen, or Invalid Subscription)
            # This matches your requirement to return specific reasons.
            return jsonify(result), HTTPStatus.FORBIDDEN

    except Exception as e:
        # Unexpected server errors
        return jsonify({"error": str(e)}), HTTPStatus.INTERNAL_SERVER_ERROR
    finally:
        db.close()  # Always close the session to prevent memory leaks