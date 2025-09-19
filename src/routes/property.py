from flask import Blueprint, request, jsonify, session
from src.models.property import Property, db
from sqlalchemy import or_, and_
from functools import wraps

property_bp = Blueprint('property', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin', False):
            return jsonify({'error': 'Acesso negado. Apenas administradores podem gerenciar propriedades.'}), 403
        return f(*args, **kwargs)
    return decorated_function

@property_bp.route('/properties', methods=['GET'])
def get_properties():
    """Listar propriedades com filtros opcionais"""
    try:
        # Parâmetros de filtro
        property_type = request.args.get('property_type', '')
        transaction_type = request.args.get('transaction_type', '')
        location = request.args.get('location', '')
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)
        min_bedrooms = request.args.get('min_bedrooms', type=int)
        max_bedrooms = request.args.get('max_bedrooms', type=int)
        min_area = request.args.get('min_area', type=float)
        max_area = request.args.get('max_area', type=float)
        
        # Construir query
        query = Property.query.filter(Property.is_active == True)
        
        # Aplicar filtros
        if property_type:
            query = query.filter(Property.property_type == property_type)
        
        if transaction_type:
            query = query.filter(Property.transaction_type == transaction_type)
        
        if location:
            query = query.filter(Property.location.contains(location))
        
        if min_price is not None:
            query = query.filter(Property.price >= min_price)
        
        if max_price is not None:
            query = query.filter(Property.price <= max_price)
        
        if min_bedrooms is not None:
            query = query.filter(Property.bedrooms >= min_bedrooms)
        
        if max_bedrooms is not None:
            query = query.filter(Property.bedrooms <= max_bedrooms)
        
        if min_area is not None:
            query = query.filter(Property.area >= min_area)
        
        if max_area is not None:
            query = query.filter(Property.area <= max_area)
        
        # Executar query
        properties = query.order_by(Property.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'properties': [prop.to_dict() for prop in properties],
            'total': len(properties)
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao buscar propriedades: {str(e)}'}), 500

@property_bp.route('/properties/<int:property_id>', methods=['GET'])
def get_property(property_id):
    """Obter uma propriedade específica"""
    try:
        property_obj = Property.query.get(property_id)
        
        if not property_obj:
            return jsonify({'error': 'Propriedade não encontrada'}), 404
        
        return jsonify({
            'success': True,
            'property': property_obj.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao buscar propriedade: {str(e)}'}), 500

@property_bp.route('/properties', methods=['POST'])
@admin_required
def create_property():
    """Criar uma nova propriedade"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
        
        # Validar campos obrigatórios
        required_fields = ['title', 'type', 'price', 'location']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'Campo obrigatório: {field}'}), 400
        
        # Mapear campos do frontend para o backend
        property_data = {
            'title': data['title'],
            'description': data.get('description', ''),
            'property_type': data['type'],  # Mapear 'type' para 'property_type'
            'transaction_type': data.get('transactionType', 'venda'),  # Mapear 'transactionType'
            'price': float(data['price']),
            'location': data['location'],
            'bedrooms': int(data['bedrooms']) if data.get('bedrooms') else None,
            'bathrooms': int(data['bathrooms']) if data.get('bathrooms') else None,
            'area': float(data['area']) if data.get('area') else None,
            'parking_spaces': int(data['parking']) if data.get('parking') else None,  # Mapear 'parking'
            'images': data.get('images', [])
        }
        
        # Criar propriedade
        property_obj = Property.from_dict(property_data)
        
        db.session.add(property_obj)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'property': property_obj.to_dict(),
            'message': 'Propriedade criada com sucesso'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro ao criar propriedade: {str(e)}'}), 500

@property_bp.route('/properties/<int:property_id>', methods=['PUT'])
@admin_required
def update_property(property_id):
    """Atualizar uma propriedade existente"""
    try:
        property_obj = Property.query.get(property_id)
        
        if not property_obj:
            return jsonify({'error': 'Propriedade não encontrada'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
        
        # Atualizar campos
        for key, value in data.items():
            if key in ['images', 'videos', 'features']:
                # Tratar listas especiais
                if key == 'images':
                    property_obj.set_images(value)
                elif key == 'videos':
                    property_obj.set_videos(value)
                elif key == 'features':
                    property_obj.set_features(value)
            elif hasattr(property_obj, key):
                setattr(property_obj, key, value)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'property': property_obj.to_dict(),
            'message': 'Propriedade atualizada com sucesso'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro ao atualizar propriedade: {str(e)}'}), 500

@property_bp.route('/properties/<int:property_id>', methods=['DELETE'])
@admin_required
def delete_property(property_id):
    """Excluir uma propriedade (soft delete)"""
    try:
        property_obj = Property.query.get(property_id)
        
        if not property_obj:
            return jsonify({'error': 'Propriedade não encontrada'}), 404
        
        # Soft delete - apenas marcar como inativa
        property_obj.is_active = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Propriedade removida com sucesso'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro ao remover propriedade: {str(e)}'}), 500

@property_bp.route('/properties/search', methods=['POST'])
def search_properties():
    """Busca avançada de propriedades"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Parâmetros de busca não fornecidos'}), 400
        
        # Construir query
        query = Property.query.filter(Property.is_active == True)
        
        # Filtros do formulário de busca
        if data.get('location'):
            query = query.filter(Property.location.contains(data['location']))
        
        if data.get('property_type'):
            query = query.filter(Property.property_type == data['property_type'])
        
        if data.get('transaction_type'):
            query = query.filter(Property.transaction_type == data['transaction_type'])
        
        if data.get('min_price'):
            query = query.filter(Property.price >= float(data['min_price']))
        
        if data.get('max_price'):
            query = query.filter(Property.price <= float(data['max_price']))
        
        # Executar busca
        properties = query.order_by(Property.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'properties': [prop.to_dict() for prop in properties],
            'total': len(properties),
            'search_params': data
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro na busca: {str(e)}'}), 500

@property_bp.route('/properties/types', methods=['GET'])
def get_property_types():
    """Listar tipos de propriedades disponíveis"""
    property_types = [
        {'value': 'apartamento', 'label': 'Apartamento'},
        {'value': 'casa', 'label': 'Casa'},
        {'value': 'galpao', 'label': 'Galpão'},
        {'value': 'garagem', 'label': 'Garagem'},
        {'value': 'loja', 'label': 'Loja'},
        {'value': 'predio_comercial', 'label': 'Prédio Comercial'},
        {'value': 'quitinete', 'label': 'Quitinete'},
        {'value': 'sala', 'label': 'Sala'},
        {'value': 'terreno', 'label': 'Terreno'}
    ]
    
    return jsonify({
        'success': True,
        'property_types': property_types
    }), 200

@property_bp.route('/properties/stats', methods=['GET'])
def get_properties_stats():
    """Obter estatísticas das propriedades"""
    try:
        total_properties = Property.query.filter(Property.is_active == True).count()
        
        # Estatísticas por tipo
        type_stats = db.session.query(
            Property.property_type,
            db.func.count(Property.id).label('count')
        ).filter(Property.is_active == True).group_by(Property.property_type).all()
        
        # Preço médio
        avg_price = db.session.query(db.func.avg(Property.price)).filter(Property.is_active == True).scalar()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_properties': total_properties,
                'average_price': float(avg_price) if avg_price else 0,
                'by_type': [{'type': stat[0], 'count': stat[1]} for stat in type_stats]
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao obter estatísticas: {str(e)}'}), 500
