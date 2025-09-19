from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Property(db.Model):
    __tablename__ = 'properties'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    property_type = db.Column(db.String(50), nullable=False)  # apartamento, casa, galpao, etc.
    transaction_type = db.Column(db.String(20), default='venda')  # sempre venda
    price = db.Column(db.Float, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    bedrooms = db.Column(db.Integer)
    bathrooms = db.Column(db.Integer)
    area = db.Column(db.Float)  # área em m²
    parking_spaces = db.Column(db.Integer)
    images = db.Column(db.Text)  # JSON string com lista de URLs das imagens
    videos = db.Column(db.Text)  # JSON string com lista de URLs dos vídeos
    features = db.Column(db.Text)  # JSON string com características adicionais
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, **kwargs):
        super(Property, self).__init__(**kwargs)
        if self.images is None:
            self.images = '[]'
        if self.videos is None:
            self.videos = '[]'
        if self.features is None:
            self.features = '[]'
    
    def get_images(self):
        """Retorna lista de imagens"""
        try:
            return json.loads(self.images) if self.images else []
        except:
            return []
    
    def set_images(self, images_list):
        """Define lista de imagens"""
        self.images = json.dumps(images_list)
    
    def get_videos(self):
        """Retorna lista de vídeos"""
        try:
            return json.loads(self.videos) if self.videos else []
        except:
            return []
    
    def set_videos(self, videos_list):
        """Define lista de vídeos"""
        self.videos = json.dumps(videos_list)
    
    def get_features(self):
        """Retorna lista de características"""
        try:
            return json.loads(self.features) if self.features else []
        except:
            return []
    
    def set_features(self, features_list):
        """Define lista de características"""
        self.features = json.dumps(features_list)
    
    def to_dict(self):
        """Converte o objeto para dicionário"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'property_type': self.property_type,
            'transaction_type': self.transaction_type,
            'price': self.price,
            'location': self.location,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'bedrooms': self.bedrooms,
            'bathrooms': self.bathrooms,
            'area': self.area,
            'parking_spaces': self.parking_spaces,
            'images': self.get_images(),
            'videos': self.get_videos(),
            'features': self.get_features(),
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @staticmethod
    def from_dict(data):
        """Cria um objeto Property a partir de um dicionário"""
        property_obj = Property()
        
        # Campos obrigatórios
        property_obj.title = data.get('title', '')
        property_obj.property_type = data.get('property_type', '')
        property_obj.price = float(data.get('price', 0))
        property_obj.location = data.get('location', '')
        
        # Campos opcionais
        property_obj.description = data.get('description', '')
        property_obj.transaction_type = data.get('transaction_type', 'venda')
        property_obj.latitude = data.get('latitude')
        property_obj.longitude = data.get('longitude')
        property_obj.bedrooms = data.get('bedrooms')
        property_obj.bathrooms = data.get('bathrooms')
        property_obj.area = data.get('area')
        property_obj.parking_spaces = data.get('parking_spaces')
        property_obj.is_active = data.get('is_active', True)
        
        # Listas
        if 'images' in data:
            property_obj.set_images(data['images'])
        if 'videos' in data:
            property_obj.set_videos(data['videos'])
        if 'features' in data:
            property_obj.set_features(data['features'])
        
        return property_obj
