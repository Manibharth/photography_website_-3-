from flask import Blueprint, request, jsonify
from models import Portfolio, Service, Testimonial

portfolio_bp = Blueprint('portfolio', __name__)


@portfolio_bp.route('/portfolio', methods=['GET'])
def get_portfolio():
    category = request.args.get('category')
    media_type = request.args.get('type')
    featured = request.args.get('featured')

    query = Portfolio.query

    if category and category != 'all':
        query = query.filter_by(category=category)
    if media_type:
        query = query.filter_by(type=media_type)
    if featured == 'true':
        query = query.filter_by(featured=True)

    items = query.order_by(Portfolio.display_order, Portfolio.created_at.desc()).all()
    return jsonify({'portfolio': [item.to_dict() for item in items]}), 200


@portfolio_bp.route('/portfolio/<int:item_id>', methods=['GET'])
def get_portfolio_item(item_id):
    item = Portfolio.query.get_or_404(item_id)
    return jsonify({'item': item.to_dict()}), 200


@portfolio_bp.route('/services', methods=['GET'])
def get_services():
    services = Service.query.order_by(Service.display_order).all()
    return jsonify({'services': [s.to_dict() for s in services]}), 200


@portfolio_bp.route('/services/<int:service_id>', methods=['GET'])
def get_service(service_id):
    service = Service.query.get_or_404(service_id)
    return jsonify({'service': service.to_dict()}), 200


@portfolio_bp.route('/testimonials', methods=['GET'])
def get_testimonials():
    featured = request.args.get('featured')
    query = Testimonial.query
    if featured == 'true':
        query = query.filter_by(featured=True)
    testimonials = query.all()
    return jsonify({'testimonials': [t.to_dict() for t in testimonials]}), 200
