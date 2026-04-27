from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db, bcrypt
from models import Booking, Portfolio, User, Service, Testimonial

admin_bp = Blueprint('admin', __name__)


def require_admin():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or user.role != 'admin':
        return None, jsonify({'error': 'Admin access required'}), 403
    return user, None, None


@admin_bp.route('/bookings', methods=['GET'])
@jwt_required()
def admin_get_bookings():
    user, err, code = require_admin()
    if err:
        return err, code

    status = request.args.get('status')
    query = Booking.query
    if status:
        query = query.filter_by(status=status)

    bookings = query.order_by(Booking.created_at.desc()).all()
    return jsonify({
        'bookings': [b.to_dict() for b in bookings],
        'total': len(bookings)
    }), 200


@admin_bp.route('/bookings/<int:booking_id>/status', methods=['PUT'])
@jwt_required()
def update_booking_status(booking_id):
    user, err, code = require_admin()
    if err:
        return err, code

    booking = Booking.query.get_or_404(booking_id)
    data = request.get_json()

    valid_statuses = ['pending', 'approved', 'rejected', 'completed']
    new_status = data.get('status')
    if new_status not in valid_statuses:
        return jsonify({'error': f'Invalid status. Must be one of: {valid_statuses}'}), 400

    booking.status = new_status
    if data.get('admin_notes'):
        booking.admin_notes = data['admin_notes']

    db.session.commit()
    return jsonify({'message': 'Booking updated', 'booking': booking.to_dict()}), 200


@admin_bp.route('/portfolio', methods=['POST'])
@jwt_required()
def add_portfolio_item():
    user, err, code = require_admin()
    if err:
        return err, code

    data = request.get_json()
    required = ['title', 'category', 'file_url']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    item = Portfolio(
        title=data['title'],
        description=data.get('description', ''),
        type=data.get('type', 'image'),
        category=data['category'],
        file_url=data['file_url'],
        thumbnail_url=data.get('thumbnail_url', data['file_url']),
        featured=data.get('featured', False),
        display_order=data.get('display_order', 0)
    )
    db.session.add(item)
    db.session.commit()
    return jsonify({'message': 'Portfolio item added', 'item': item.to_dict()}), 201


@admin_bp.route('/portfolio/<int:item_id>', methods=['PUT'])
@jwt_required()
def update_portfolio_item(item_id):
    user, err, code = require_admin()
    if err:
        return err, code

    item = Portfolio.query.get_or_404(item_id)
    data = request.get_json()

    for field in ['title', 'description', 'type', 'category', 'file_url', 'thumbnail_url']:
        if data.get(field) is not None:
            setattr(item, field, data[field])
    if 'featured' in data:
        item.featured = data['featured']
    if 'display_order' in data:
        item.display_order = data['display_order']

    db.session.commit()
    return jsonify({'message': 'Portfolio item updated', 'item': item.to_dict()}), 200


@admin_bp.route('/portfolio/<int:item_id>', methods=['DELETE'])
@jwt_required()
def delete_portfolio_item(item_id):
    user, err, code = require_admin()
    if err:
        return err, code

    item = Portfolio.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({'message': 'Portfolio item deleted'}), 200


@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def admin_get_users():
    user, err, code = require_admin()
    if err:
        return err, code

    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify({'users': [u.to_dict() for u in users], 'total': len(users)}), 200


@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
def admin_stats():
    user, err, code = require_admin()
    if err:
        return err, code

    return jsonify({
        'total_bookings': Booking.query.count(),
        'pending_bookings': Booking.query.filter_by(status='pending').count(),
        'approved_bookings': Booking.query.filter_by(status='approved').count(),
        'total_users': User.query.filter_by(role='user').count(),
        'total_portfolio': Portfolio.query.count(),
        'total_services': Service.query.count()
    }), 200


@admin_bp.route('/services', methods=['POST'])
@jwt_required()
def add_service():
    user, err, code = require_admin()
    if err:
        return err, code

    data = request.get_json()
    service = Service(
        name=data['name'],
        description=data.get('description', ''),
        price=float(data['price']),
        duration=data.get('duration', ''),
        features=data.get('features', []),
        image_url=data.get('image_url', ''),
        popular=data.get('popular', False)
    )
    db.session.add(service)
    db.session.commit()
    return jsonify({'message': 'Service added', 'service': service.to_dict()}), 201
