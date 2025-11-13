from datetime import datetime
from app import db, bcrypt

class User(db.Model):
    """Modelo de usuário"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relacionamento com postagens
    posts = db.relationship('Post', backref='author', lazy='dynamic', cascade='all, delete-orphan')

    # Relacionamento para seguir outros usuários (opcional para expansão futura)
    following = db.relationship(
        'User',
        secondary='followers',
        primaryjoin='User.id == followers.c.follower_id',
        secondaryjoin='User.id == followers.c.followed_id',
        backref=db.backref('followers', lazy='dynamic'),
        lazy='dynamic'
    )

    def set_password(self, password):
        """Hash da senha"""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        """Verificar senha"""
        return bcrypt.check_password_hash(self.password_hash, password)

    def follow(self, user):
        """Seguir um usuário"""
        if not self.is_following(user):
            self.following.append(user)

    def unfollow(self, user):
        """Deixar de seguir um usuário"""
        if self.is_following(user):
            self.following.remove(user)

    def is_following(self, user):
        """Verificar se está seguindo um usuário"""
        return self.following.filter(followers.c.followed_id == user.id).count() > 0

    def to_dict(self):
        """Converter para dicionário"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'posts_count': self.posts.count(),
            'followers_count': self.followers.count(),
            'following_count': self.following.count()
        }

    def __repr__(self):
        return f'<User {self.username}>'


# Tabela de associação para seguidores
followers = db.Table('followers',
    db.Column('follower_id', db.Integer, db.ForeignKey('users.id'), primary_key=True),
    db.Column('followed_id', db.Integer, db.ForeignKey('users.id'), primary_key=True),
    db.Column('created_at', db.DateTime, default=datetime.utcnow)
)


class Post(db.Model):
    """Modelo de postagem"""
    __tablename__ = 'posts'

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(280), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

    def to_dict(self):
        """Converter para dicionário"""
        return {
            'id': self.id,
            'content': self.content,
            'created_at': self.created_at.isoformat(),
            'user_id': self.user_id,
            'author': {
                'id': self.author.id,
                'username': self.author.username
            }
        }

    def __repr__(self):
        return f'<Post {self.id} by {self.author.username}>'
