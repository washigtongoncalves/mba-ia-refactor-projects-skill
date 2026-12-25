"""Script para popular o banco com dados iniciais. Apaga o que existir. Só roda no modo local."""
import sys
from datetime import timedelta

from app import create_app
from config.settings import SettingsError, load_settings
from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.clock import utc_now

# Contas de demonstração, com senhas conhecidas.
USERS = (
    {'name': 'João Silva', 'email': 'joao@email.com', 'password': '1234', 'role': 'admin'},
    {'name': 'Maria Santos', 'email': 'maria@email.com', 'password': 'abcd', 'role': 'user'},
    {'name': 'Pedro Oliveira', 'email': 'pedro@email.com', 'password': 'pass', 'role': 'manager'},
)

CATEGORIES = (
    {'name': 'Backend', 'description': 'Tarefas de backend', 'color': '#3498db'},
    {'name': 'Frontend', 'description': 'Tarefas de frontend', 'color': '#2ecc71'},
    {'name': 'DevOps', 'description': 'Tarefas de infraestrutura', 'color': '#e74c3c'},
    {'name': 'Bug', 'description': 'Correção de bugs', 'color': '#e67e22'},
)

# owner e category apontam para os nomes acima. due_in_days conta a partir de hoje.
TASKS = (
    {'title': 'Implementar autenticação JWT', 'description': 'Adicionar autenticação real com JWT', 'status': 'pending', 'priority': 1, 'owner': 'João Silva', 'category': 'Backend', 'due_in_days': -3},
    {'title': 'Criar tela de login', 'description': 'Tela de login responsiva', 'status': 'in_progress', 'priority': 2, 'owner': 'Maria Santos', 'category': 'Frontend', 'due_in_days': 5},
    {'title': 'Configurar CI/CD', 'description': 'Pipeline com GitHub Actions', 'status': 'done', 'priority': 2, 'owner': 'Pedro Oliveira', 'category': 'DevOps', 'tags': 'devops,ci,github'},
    {'title': 'Corrigir bug no filtro de busca', 'description': 'Filtro não funciona com caracteres especiais', 'status': 'pending', 'priority': 1, 'owner': 'João Silva', 'category': 'Bug', 'due_in_days': -1},
    {'title': 'Adicionar paginação na API', 'description': 'Endpoints retornam todos os registros', 'status': 'pending', 'priority': 3, 'owner': 'João Silva', 'category': 'Backend', 'due_in_days': 10},
    {'title': 'Escrever testes unitários', 'description': 'Cobertura mínima de 80%', 'status': 'pending', 'priority': 2, 'owner': 'Maria Santos', 'category': 'Backend'},
    {'title': 'Documentar API com Swagger', 'description': 'Gerar documentação automática', 'status': 'cancelled', 'priority': 4, 'owner': 'Pedro Oliveira', 'category': 'Backend'},
    {'title': 'Refatorar models', 'description': 'Melhorar organização dos models', 'status': 'in_progress', 'priority': 3, 'owner': 'Maria Santos', 'category': 'Backend', 'tags': 'refactor,tech-debt'},
    {'title': 'Configurar monitoramento', 'description': 'Prometheus + Grafana', 'status': 'pending', 'priority': 4, 'owner': 'Pedro Oliveira', 'category': 'DevOps', 'due_in_days': 20},
    {'title': 'Melhorar validações de input', 'description': 'Usar marshmallow ou pydantic', 'status': 'pending', 'priority': 3, 'owner': 'João Silva', 'category': 'Backend', 'tags': 'improvement,validation'},
)


def seed_data():
    """Troca todos os dados em uma única transação: ou entra tudo, ou nada muda."""
    try:
        for model in (Task, User, Category):
            db.session.execute(db.delete(model))
        users = {fields['name']: _add(User(), fields) for fields in USERS}
        categories = {fields['name']: Category(**fields) for fields in CATEGORIES}
        db.session.add_all(categories.values())
        db.session.flush()
        for fields in TASKS:
            _add(Task(), _task_fields(fields, users, categories), utc_now())
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise


def _add(record, fields, *apply_arguments):
    record.apply(fields, *apply_arguments)
    db.session.add(record)
    return record


def _task_fields(definition, users, categories):
    due_in_days = definition.get('due_in_days')
    return {
        'title': definition['title'],
        'description': definition['description'],
        'status': definition['status'],
        'priority': definition['priority'],
        'user_id': users[definition['owner']].id,
        'category_id': categories[definition['category']].id,
        'due_date': None if due_in_days is None else utc_now() + timedelta(days=due_in_days),
        'tags': definition.get('tags'),
    }


def main():
    try:
        settings = load_settings()
    except SettingsError as error:
        sys.exit(f'Configuração inválida: {error}')
    if settings.production:
        sys.exit('O seed apaga os dados e cria contas com senha conhecida: não roda em produção.')
    with create_app(settings).app_context():
        seed_data()
        print('Seed concluído com sucesso!')
        print(f'  {len(User.list_all())} usuários')
        print(f'  {Category.count()} categorias')
        print(f'  {Task.count_where()} tasks')


if __name__ == '__main__':
    main()
