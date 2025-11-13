#!/usr/bin/env python3
"""
Script de teste para a API de Rede Social
Execute a aplicação primeiro: python app.py
"""

import requests
import json

BASE_URL = "http://localhost:5000/api"

def print_response(response):
    """Imprime a resposta formatada"""
    print(f"Status: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except:
        print(response.text)
    print("-" * 80)

def test_api():
    """Testa os principais endpoints da API"""

    print("=" * 80)
    print("TESTE DA API DE REDE SOCIAL")
    print("=" * 80)

    # 1. Registrar usuário 1
    print("\n1. Registrando usuário 'joao'...")
    response = requests.post(f"{BASE_URL}/register", json={
        "username": "joao",
        "email": "joao@example.com",
        "password": "senha123"
    })
    print_response(response)

    # 2. Registrar usuário 2
    print("2. Registrando usuário 'maria'...")
    response = requests.post(f"{BASE_URL}/register", json={
        "username": "maria",
        "email": "maria@example.com",
        "password": "senha456"
    })
    print_response(response)

    # 3. Login usuário 1
    print("3. Fazendo login como 'joao'...")
    response = requests.post(f"{BASE_URL}/login", json={
        "username": "joao",
        "password": "senha123"
    })
    print_response(response)

    if response.status_code == 200:
        joao_token = response.json()["access_token"]
        headers_joao = {"Authorization": f"Bearer {joao_token}"}
    else:
        print("Erro no login! Abortando testes.")
        return

    # 4. Login usuário 2
    print("4. Fazendo login como 'maria'...")
    response = requests.post(f"{BASE_URL}/login", json={
        "username": "maria",
        "password": "senha456"
    })
    print_response(response)

    if response.status_code == 200:
        maria_token = response.json()["access_token"]
        headers_maria = {"Authorization": f"Bearer {maria_token}"}
    else:
        print("Erro no login! Abortando testes.")
        return

    # 5. Criar postagem (João)
    print("5. João cria uma postagem...")
    response = requests.post(f"{BASE_URL}/posts",
        headers=headers_joao,
        json={"content": "Olá, esta é minha primeira postagem!"}
    )
    print_response(response)
    joao_post_id = response.json().get("post", {}).get("id")

    # 6. Criar postagem (Maria)
    print("6. Maria cria uma postagem...")
    response = requests.post(f"{BASE_URL}/posts",
        headers=headers_maria,
        json={"content": "Bem-vinda à rede social! 🎉"}
    )
    print_response(response)

    # 7. Criar mais postagens
    print("7. Criando mais postagens...")
    posts = [
        "Estudando Flask e Python hoje!",
        "Adoro programar APIs REST",
        "Quem mais curte desenvolvimento backend?"
    ]

    for content in posts:
        response = requests.post(f"{BASE_URL}/posts",
            headers=headers_joao,
            json={"content": content}
        )
        print(f"   Postagem criada: {response.status_code}")

    print("-" * 80)

    # 8. Testar validação (postagem vazia)
    print("\n8. Testando validação: postagem vazia...")
    response = requests.post(f"{BASE_URL}/posts",
        headers=headers_joao,
        json={"content": ""}
    )
    print_response(response)

    # 9. Testar validação (postagem muito longa)
    print("9. Testando validação: postagem com mais de 280 caracteres...")
    long_content = "a" * 281
    response = requests.post(f"{BASE_URL}/posts",
        headers=headers_joao,
        json={"content": long_content}
    )
    print_response(response)

    # 10. Ver feed (João)
    print("10. João visualiza o feed...")
    response = requests.get(f"{BASE_URL}/feed", headers=headers_joao)
    print_response(response)

    # 11. Maria segue João
    print("11. Maria segue João...")
    response = requests.post(f"{BASE_URL}/users/1/follow", headers=headers_maria)
    print_response(response)

    # 12. Ver feed personalizado (Maria)
    print("12. Maria visualiza o feed (agora personalizado)...")
    response = requests.get(f"{BASE_URL}/feed", headers=headers_maria)
    print_response(response)

    # 13. Ver perfil do usuário
    print("13. Visualizando perfil de João...")
    response = requests.get(f"{BASE_URL}/users/1", headers=headers_maria)
    print_response(response)

    # 14. Ver postagens de um usuário específico
    print("14. Visualizando postagens de João...")
    response = requests.get(f"{BASE_URL}/posts/user/1", headers=headers_maria)
    print_response(response)

    # 15. João tenta deletar postagem de Maria (deve falhar)
    print("15. João tenta deletar postagem de Maria (deve falhar)...")
    response = requests.delete(f"{BASE_URL}/posts/2", headers=headers_joao)
    print_response(response)

    # 16. João deleta sua própria postagem
    if joao_post_id:
        print(f"16. João deleta sua postagem (ID: {joao_post_id})...")
        response = requests.delete(f"{BASE_URL}/posts/{joao_post_id}", headers=headers_joao)
        print_response(response)

    # 17. Ver dados do usuário autenticado
    print("17. João visualiza seus próprios dados...")
    response = requests.get(f"{BASE_URL}/me", headers=headers_joao)
    print_response(response)

    print("=" * 80)
    print("TESTES CONCLUÍDOS!")
    print("=" * 80)

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("\nERRO: Não foi possível conectar à API.")
        print("Certifique-se de que a aplicação está rodando em http://localhost:5000")
        print("Execute: python app.py")
    except Exception as e:
        print(f"\nERRO: {e}")
