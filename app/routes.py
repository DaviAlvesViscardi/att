from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity
)
from app import db
from app.models import User, Post
from app.config import Config

api = Blueprint('api', __name__, url_prefix='/api')


# ==================== AUTENTICAÇÃO ====================

@api.route('/register', methods=['POST'])
def register():
    """Registrar novo usuário"""
    data = request.get_json()

    # Validações
    if not data:
        return jsonify({'error': 'Dados não fornecidos'}), 400

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({'error': 'Username, email e password são obrigatórios'}), 400

    if len(username) < 3:
        return jsonify({'error': 'Username deve ter pelo menos 3 caracteres'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password deve ter pelo menos 6 caracteres'}), 400

    # Verificar se usuário já existe
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username já está em uso'}), 409

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email já está em uso'}), 409

    # Criar novo usuário
    user = User(username=username, email=email)
    user.set_password(password)

    try:
        db.session.add(user)
        db.session.commit()
        return jsonify({
            'message': 'Usuário criado com sucesso',
            'user': user.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao criar usuário'}), 500


@api.route('/login', methods=['POST'])
def login():
    """Login de usuário"""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Dados não fornecidos'}), 400

    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username e password são obrigatórios'}), 400

    # Buscar usuário
    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({'error': 'Credenciais inválidas'}), 401

    # Criar tokens
    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)

    return jsonify({
        'message': 'Login realizado com sucesso',
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': user.to_dict()
    }), 200


@api.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Renovar access token"""
    current_user_id = get_jwt_identity()
    access_token = create_access_token(identity=current_user_id)
    return jsonify({'access_token': access_token}), 200


@api.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Obter dados do usuário autenticado"""
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    return jsonify({'user': user.to_dict()}), 200


# ==================== POSTAGENS ====================

@api.route('/posts', methods=['POST'])
@jwt_required()
def create_post():
    """Criar nova postagem"""
    current_user_id = get_jwt_identity()
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Dados não fornecidos'}), 400

    content = data.get('content')

    # Validações
    if not content:
        return jsonify({'error': 'O conteúdo da postagem não pode ser vazio'}), 400

    content = content.strip()

    if not content:
        return jsonify({'error': 'O conteúdo da postagem não pode ser vazio'}), 400

    if len(content) > Config.MAX_POST_LENGTH:
        return jsonify({
            'error': f'O conteúdo da postagem não pode exceder {Config.MAX_POST_LENGTH} caracteres'
        }), 400

    # Criar postagem
    post = Post(content=content, user_id=current_user_id)

    try:
        db.session.add(post)
        db.session.commit()
        return jsonify({
            'message': 'Postagem criada com sucesso',
            'post': post.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao criar postagem'}), 500


@api.route('/posts/<int:post_id>', methods=['DELETE'])
@jwt_required()
def delete_post(post_id):
    """Deletar postagem pelo ID"""
    current_user_id = get_jwt_identity()

    post = Post.query.get(post_id)

    if not post:
        return jsonify({'error': 'Postagem não encontrada'}), 404

    # Verificar se o usuário é o autor da postagem
    if post.user_id != current_user_id:
        return jsonify({'error': 'Você não tem permissão para deletar esta postagem'}), 403

    try:
        db.session.delete(post)
        db.session.commit()
        return jsonify({'message': 'Postagem deletada com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao deletar postagem'}), 500


@api.route('/feed', methods=['GET'])
@jwt_required()
def get_feed():
    """Obter feed de notícias com as últimas postagens"""
    current_user_id = get_jwt_identity()

    # Parâmetros de paginação
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', Config.FEED_PAGE_SIZE, type=int)

    # Limitar per_page para evitar sobrecarga
    per_page = min(per_page, 100)

    # Buscar usuário atual
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    # Obter IDs dos usuários seguidos
    followed_ids = [user.id for user in current_user.following.all()]

    # Se o usuário segue alguém, mostrar postagens de quem ele segue + suas próprias
    # Se não segue ninguém, mostrar todas as postagens
    if followed_ids:
        # Feed personalizado: postagens de quem o usuário segue + suas próprias
        followed_ids.append(current_user_id)
        posts_query = Post.query.filter(Post.user_id.in_(followed_ids))
    else:
        # Feed global: todas as postagens
        posts_query = Post.query

    # Ordenar por data de criação (mais recentes primeiro) e paginar
    posts_pagination = posts_query.order_by(Post.created_at.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    posts = [post.to_dict() for post in posts_pagination.items]

    return jsonify({
        'posts': posts,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total_posts': posts_pagination.total,
            'total_pages': posts_pagination.pages,
            'has_next': posts_pagination.has_next,
            'has_prev': posts_pagination.has_prev
        }
    }), 200


@api.route('/posts/user/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user_posts(user_id):
    """Obter todas as postagens de um usuário específico"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', Config.FEED_PAGE_SIZE, type=int)
    per_page = min(per_page, 100)

    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    posts_pagination = Post.query.filter_by(user_id=user_id).order_by(
        Post.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)

    posts = [post.to_dict() for post in posts_pagination.items]

    return jsonify({
        'user': user.to_dict(),
        'posts': posts,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total_posts': posts_pagination.total,
            'total_pages': posts_pagination.pages,
            'has_next': posts_pagination.has_next,
            'has_prev': posts_pagination.has_prev
        }
    }), 200


# ==================== SEGUIR USUÁRIOS ====================

@api.route('/users/<int:user_id>/follow', methods=['POST'])
@jwt_required()
def follow_user(user_id):
    """Seguir um usuário"""
    current_user_id = get_jwt_identity()

    if current_user_id == user_id:
        return jsonify({'error': 'Você não pode seguir a si mesmo'}), 400

    current_user = User.query.get(current_user_id)
    user_to_follow = User.query.get(user_id)

    if not user_to_follow:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    if current_user.is_following(user_to_follow):
        return jsonify({'error': 'Você já segue este usuário'}), 400

    current_user.follow(user_to_follow)
    db.session.commit()

    return jsonify({'message': f'Você agora segue {user_to_follow.username}'}), 200


@api.route('/users/<int:user_id>/unfollow', methods=['POST'])
@jwt_required()
def unfollow_user(user_id):
    """Deixar de seguir um usuário"""
    current_user_id = get_jwt_identity()

    if current_user_id == user_id:
        return jsonify({'error': 'Você não pode deixar de seguir a si mesmo'}), 400

    current_user = User.query.get(current_user_id)
    user_to_unfollow = User.query.get(user_id)

    if not user_to_unfollow:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    if not current_user.is_following(user_to_unfollow):
        return jsonify({'error': 'Você não segue este usuário'}), 400

    current_user.unfollow(user_to_unfollow)
    db.session.commit()

    return jsonify({'message': f'Você deixou de seguir {user_to_unfollow.username}'}), 200


@api.route('/users/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """Obter informações de um usuário"""
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    return jsonify({'user': user.to_dict()}), 200


# ==================== PÁGINA INICIAL ====================

@api.route('/', methods=['GET'])
def index():
    """Endpoint de verificação da API"""
    return jsonify({
        'message': 'API de Rede Social',
        'version': '1.0',
        'endpoints': {
            'auth': [
                'POST /api/register',
                'POST /api/login',
                'POST /api/refresh',
                'GET /api/me'
            ],
            'posts': [
                'POST /api/posts',
                'DELETE /api/posts/<id>',
                'GET /api/feed',
                'GET /api/posts/user/<user_id>'
            ],
            'social': [
                'POST /api/users/<id>/follow',
                'POST /api/users/<id>/unfollow',
                'GET /api/users/<id>'
            ]
        }
    }), 200
