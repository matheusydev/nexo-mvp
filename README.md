# Nexo MVP

Plataforma de oportunidades (Django 5.2): feed, criação de oportunidades, candidaturas, mensagens, perfil e administração.

## Rodando localmente

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Linux/macOS: cp .env.example .env
python manage.py migrate
python manage.py createsuperuser   # conta staff: acessa /administracao/
python manage.py runserver
```

O `.env` é obrigatório: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG` e `DJANGO_ALLOWED_HOSTS` vêm dele (o `.env.example` já serve para desenvolvimento; em produção troque a chave e desligue o debug).
Sem `DB_HOST` no `.env` o projeto usa SQLite (`db.sqlite3`); com as variáveis `DB_*` preenchidas, usa o PostgreSQL do Supabase.
Fotos de perfil ficam em `media/` e são servidas pelo Django só com `DEBUG` ligado.

## Testes

```bash
python manage.py test
```
