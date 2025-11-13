# API de Rede Social

Backend completo em Flask para gerenciar postagens e feed de notícias em uma rede social simples.

## Funcionalidades

- Autenticação JWT (JSON Web Token)
- Criação, exclusão e visualização de postagens
- Feed de notícias personalizado
- Sistema de seguir/deixar de seguir usuários
- Validação de conteúdo (máximo 280 caracteres)
- Data/hora automática de criação das postagens

## Tecnologias

- Flask 3.0
- SQLAlchemy (ORM)
- JWT Extended (Autenticação)
- Bcrypt (Hash de senhas)
- SQLite (Banco de dados padrão)

## Instalação

### 1. Clone o repositório

```bash
git clone <url-do-repositorio>
cd att
```

### 2. Crie um ambiente virtual

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente (opcional)

```bash
cp .env.example .env
# Edite o arquivo .env com suas configurações
```

### 5. Execute a aplicação

```bash
python app.py
```

A API estará disponível em `http://localhost:5000`

## Estrutura do Projeto

```
att/
├── app/
│   ├── __init__.py       # Inicialização da aplicação
│   ├── config.py         # Configurações
│   ├── models.py         # Modelos do banco de dados
│   └── routes.py         # Rotas/Endpoints da API
├── app.py                # Arquivo principal
├── requirements.txt      # Dependências
├── .env.example          # Exemplo de variáveis de ambiente
├── .gitignore           # Arquivos ignorados pelo Git
└── README.md            # Este arquivo
```

## Endpoints da API

### Autenticação

#### Registrar novo usuário
```http
POST /api/register
Content-Type: application/json

{
  "username": "joao",
  "email": "joao@example.com",
  "password": "senha123"
}
```

Resposta (201 Created):
```json
{
  "message": "Usuário criado com sucesso",
  "user": {
    "id": 1,
    "username": "joao",
    "email": "joao@example.com",
    "created_at": "2025-11-13T00:00:00",
    "posts_count": 0,
    "followers_count": 0,
    "following_count": 0
  }
}
```

#### Login
```http
POST /api/login
Content-Type: application/json

{
  "username": "joao",
  "password": "senha123"
}
```

Resposta (200 OK):
```json
{
  "message": "Login realizado com sucesso",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "joao",
    "email": "joao@example.com",
    "created_at": "2025-11-13T00:00:00",
    "posts_count": 0,
    "followers_count": 0,
    "following_count": 0
  }
}
```

#### Renovar token
```http
POST /api/refresh
Authorization: Bearer <refresh_token>
```

#### Obter dados do usuário autenticado
```http
GET /api/me
Authorization: Bearer <access_token>
```

### Postagens

#### Criar nova postagem
```http
POST /api/posts
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "content": "Minha primeira postagem!"
}
```

Resposta (201 Created):
```json
{
  "message": "Postagem criada com sucesso",
  "post": {
    "id": 1,
    "content": "Minha primeira postagem!",
    "created_at": "2025-11-13T00:00:00",
    "user_id": 1,
    "author": {
      "id": 1,
      "username": "joao"
    }
  }
}
```

#### Deletar postagem
```http
DELETE /api/posts/1
Authorization: Bearer <access_token>
```

Resposta (200 OK):
```json
{
  "message": "Postagem deletada com sucesso"
}
```

#### Ver feed de notícias
```http
GET /api/feed?page=1&per_page=20
Authorization: Bearer <access_token>
```

Resposta (200 OK):
```json
{
  "posts": [
    {
      "id": 1,
      "content": "Minha primeira postagem!",
      "created_at": "2025-11-13T00:00:00",
      "user_id": 1,
      "author": {
        "id": 1,
        "username": "joao"
      }
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total_posts": 1,
    "total_pages": 1,
    "has_next": false,
    "has_prev": false
  }
}
```

#### Ver postagens de um usuário específico
```http
GET /api/posts/user/1?page=1&per_page=20
Authorization: Bearer <access_token>
```

### Relacionamentos Sociais

#### Seguir um usuário
```http
POST /api/users/2/follow
Authorization: Bearer <access_token>
```

#### Deixar de seguir um usuário
```http
POST /api/users/2/unfollow
Authorization: Bearer <access_token>
```

#### Ver perfil de um usuário
```http
GET /api/users/1
Authorization: Bearer <access_token>
```

## Validações

### Registro de usuário
- Username: mínimo 3 caracteres
- Password: mínimo 6 caracteres
- Email: deve ser único
- Username: deve ser único

### Postagens
- Conteúdo: não pode ser vazio
- Conteúdo: máximo 280 caracteres
- Usuário: deve estar autenticado

### Exclusão de postagem
- Usuário: deve ser o autor da postagem
- Usuário: deve estar autenticado

## Segurança

- Senhas são criptografadas com bcrypt
- Autenticação via JWT (JSON Web Tokens)
- Tokens de acesso expiram em 1 hora
- Tokens de refresh expiram em 30 dias
- Validação de permissões em todas as rotas protegidas

## Feed de Notícias

O feed funciona da seguinte forma:

1. Se o usuário segue outros usuários: mostra postagens de quem ele segue + suas próprias postagens
2. Se o usuário não segue ninguém: mostra todas as postagens (feed global)
3. As postagens são ordenadas por data de criação (mais recentes primeiro)
4. Suporta paginação (padrão: 20 postagens por página)

## Exemplos de Uso com cURL

### 1. Registrar usuário
```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{"username":"joao","email":"joao@example.com","password":"senha123"}'
```

### 2. Fazer login
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"joao","password":"senha123"}'
```

### 3. Criar postagem
```bash
curl -X POST http://localhost:5000/api/posts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -d '{"content":"Minha primeira postagem!"}'
```

### 4. Ver feed
```bash
curl -X GET http://localhost:5000/api/feed \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

### 5. Deletar postagem
```bash
curl -X DELETE http://localhost:5000/api/posts/1 \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

## Testando com Postman ou Insomnia

1. Importe a coleção de endpoints
2. Configure uma variável de ambiente `base_url` = `http://localhost:5000`
3. Após fazer login, salve o `access_token` em uma variável de ambiente
4. Use `Bearer {{access_token}}` no header Authorization

## Configurações Avançadas

### Usando PostgreSQL

1. Instale o driver PostgreSQL:
```bash
pip install psycopg2-binary
```

2. Configure a variável de ambiente:
```bash
DATABASE_URL=postgresql://username:password@localhost/social_network
```

### Usando MySQL

1. Instale o driver MySQL:
```bash
pip install pymysql
```

2. Configure a variável de ambiente:
```bash
DATABASE_URL=mysql://username:password@localhost/social_network
```

## Desenvolvimento

### Estrutura de Dados

**User**
- id (Integer, PK)
- username (String, único)
- email (String, único)
- password_hash (String)
- created_at (DateTime)

**Post**
- id (Integer, PK)
- content (String, max 280)
- created_at (DateTime)
- user_id (Integer, FK)

**Followers** (Tabela de associação)
- follower_id (Integer, FK)
- followed_id (Integer, FK)
- created_at (DateTime)

## Tratamento de Erros

A API retorna códigos HTTP apropriados:

- 200: Sucesso
- 201: Criado com sucesso
- 400: Requisição inválida
- 401: Não autenticado
- 403: Sem permissão
- 404: Não encontrado
- 409: Conflito (ex: username já existe)
- 500: Erro interno do servidor

## Próximos Passos

Funcionalidades que podem ser adicionadas:

- [ ] Curtidas nas postagens
- [ ] Comentários
- [ ] Compartilhamentos
- [ ] Notificações
- [ ] Upload de imagens
- [ ] Hashtags
- [ ] Busca de usuários e postagens
- [ ] Timeline infinita (infinite scroll)
- [ ] Rate limiting
- [ ] Testes unitários

## Licença

MIT

## Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou pull requests.
