from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from datetime import datetime
from extensions import db
from models import Booking

booking_bp = Blueprint('booking', __name__)


@booking_bp.route('/bookings', methods=['POST'])
def create_booking():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    required = ['name', 'email', 'phone', 'event_type', 'event_date']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    try:
        event_date = datetime.strptime(data['event_date'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

    user_id = None
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
        if identity:
            user_id = int(identity)
    except Exception:
        pass

    booking = Booking(
        user_id=user_id,
        name=data['name'].strip(),
        email=data['email'].strip().lower(),
        phone=data['phone'].strip(),
        event_type=data['event_type'],
        event_date=event_date,
        message=data.get('message', '').strip()
    )
    db.session.add(booking)
    db.session.commit()

    return jsonify({
        'message': 'Booking submitted successfully! We will contact you within 24 hours.',
        'booking': booking.to_dict()
    }), 201


@booking_bp.route('/bookings/me', methods=['GET'])
@jwt_required()
def get_my_bookings():
    user_id = int(get_jwt_identity())
    bookings = Booking.query.filter_by(user_id=user_id)\
        .order_by(Booking.created_at.desc()).all()
    return jsonify({'bookings': [b.to_dict() for b in bookings]}), 200


@booking_bp.route('/bookings/<int:booking_id>', methods=['GET'])
@jwt_required()
def get_booking(booking_id):
    user_id = int(get_jwt_identity())
    booking = Booking.query.get_or_404(booking_id)

    if booking.user_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403

    return jsonify({'booking': booking.to_dict()}), 200
