import os
import uuid
from flask import Blueprint, request, jsonify, current_app, send_from_directory, session
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from functools import wraps

upload_bp = Blueprint('upload', __name__)

# Configurações de upload
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'wmv', 'flv', 'webm'}
MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10MB
MAX_VIDEO_SIZE = 100 * 1024 * 1024  # 100MB

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin', False):
            return jsonify({'error': 'Acesso negado. Apenas administradores podem fazer upload.'}), 403
        return f(*args, **kwargs)
    return decorated_function

def allowed_file(filename, file_type):
    if '.' not in filename:
        return False
    
    extension = filename.rsplit('.', 1)[1].lower()
    
    if file_type == 'image':
        return extension in ALLOWED_IMAGE_EXTENSIONS
    elif file_type == 'video':
        return extension in ALLOWED_VIDEO_EXTENSIONS
    
    return False

def get_upload_folder():
    """Cria e retorna o diretório de upload"""
    upload_folder = os.path.join(current_app.static_folder, 'uploads')
    os.makedirs(upload_folder, exist_ok=True)
    return upload_folder

@upload_bp.route('/upload', methods=['POST'])
@admin_required
def upload_file():
    try:
        # Verificar se há arquivo na requisição
        if 'file' not in request.files:
            return jsonify({'error': 'Nenhum arquivo enviado'}), 400
        
        file = request.files['file']
        file_type = request.form.get('type', '')
        
        # Verificar se arquivo foi selecionado
        if file.filename == '':
            return jsonify({'error': 'Nenhum arquivo selecionado'}), 400
        
        # Verificar tipo de arquivo
        if not allowed_file(file.filename, file_type):
            return jsonify({'error': 'Tipo de arquivo não permitido'}), 400
        
        # Verificar tamanho do arquivo
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        max_size = MAX_VIDEO_SIZE if file_type == 'video' else MAX_IMAGE_SIZE
        if file_size > max_size:
            return jsonify({'error': f'Arquivo muito grande. Máximo: {max_size // (1024*1024)}MB'}), 400
        
        # Gerar nome único para o arquivo
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        
        # Salvar arquivo
        upload_folder = get_upload_folder()
        file_path = os.path.join(upload_folder, unique_filename)
        file.save(file_path)
        
        # Retornar informações do arquivo
        return jsonify({
            'success': True,
            'filename': unique_filename,
            'original_name': filename,
            'file_type': file_type,
            'file_size': file_size,
            'url': f'/uploads/{unique_filename}'
        }), 200
        
    except RequestEntityTooLarge:
        return jsonify({'error': 'Arquivo muito grande'}), 413
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@upload_bp.route('/uploads/<filename>')
def uploaded_file(filename):
    """Servir arquivos uploadados"""
    upload_folder = get_upload_folder()
    return send_from_directory(upload_folder, filename)

@upload_bp.route('/uploads', methods=['GET'])
@admin_required
def list_uploads():
    """Listar todos os arquivos uploadados"""
    try:
        upload_folder = get_upload_folder()
        files = []
        
        for filename in os.listdir(upload_folder):
            file_path = os.path.join(upload_folder, filename)
            if os.path.isfile(file_path):
                file_stats = os.stat(file_path)
                files.append({
                    'filename': filename,
                    'size': file_stats.st_size,
                    'url': f'/uploads/{filename}',
                    'created_at': file_stats.st_ctime
                })
        
        return jsonify({'files': files}), 200
    except Exception as e:
        return jsonify({'error': f'Erro ao listar arquivos: {str(e)}'}), 500
