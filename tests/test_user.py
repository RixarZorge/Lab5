from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)

# Существующие пользователи (из src/fake_db/database.py)
users = [
    {
        'id': 1,
        'name': 'Ivan Ivanov',
        'email': 'i.i.ivanov@mail.com',
    },
    {
        'id': 2,
        'name': 'Petr Petrov',
        'email': 'p.p.petrov@mail.com',
    }
]

def test_get_existed_user():
    '''Получение существующего пользователя'''
    response = client.get("/api/v1/user", params={'email': users[0]['email']})
    assert response.status_code == 200
    assert response.json() == users[0]

def test_get_unexisted_user():
    '''Получение несуществующего пользователя'''
    response = client.get("/api/v1/user", params={'email': 'nonexistent@mail.com'})
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}

def test_create_user_with_valid_email():
    '''Создание пользователя с уникальной почтой'''
    new_user_data = {
        "name": "New User",
        "email": "new.user@mail.com"
    }
    response = client.post("/api/v1/user", json=new_user_data)
    assert response.status_code == 201
    # Роутер возвращает только ID созданного пользователя (int)
    assert isinstance(response.json(), int)

def test_create_user_with_invalid_email():
    '''Создание пользователя с почтой, которую использует другой пользователь'''
    # Берем email первого существующего пользователя
    duplicate_user_data = {
        "name": "Duplicate User",
        "email": users[0]['email']
    }
    response = client.post("/api/v1/user", json=duplicate_user_data)
    assert response.status_code == 409
    assert response.json() == {"detail": "User with this email already exists"}

def test_delete_user():
    '''Удаление пользователя'''
    # Удаляем второго существующего пользователя
    response = client.delete("/api/v1/user", params={'email': users[1]['email']})
    assert response.status_code == 204
    
    # Проверяем, что пользователь действительно удален
    response_check = client.get("/api/v1/user", params={'email': users[1]['email']})
    assert response_check.status_code == 404
