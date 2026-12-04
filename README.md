# Nexo MVP

Plataforma de oportunidades (Django 5.2): feed, criação de oportunidades, candidaturas, mensagens, perfil e administração.

## Rodando localmente

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Linux/macOS: cp .env.example .env
python manage.py migrate
python manage.py createsuperuser   # conta staff: acessa /administracao/ e /admin/
python manage.py runserver
```

O `.env` é obrigatório: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG` e `DJANGO_ALLOWED_HOSTS` vêm dele (o `.env.example` já serve para desenvolvimento; em produção troque a chave e desligue o debug).
Sem `DB_HOST` no `.env` o projeto usa SQLite (`db.sqlite3`); com as variáveis `DB_*` preenchidas, usa o PostgreSQL do Supabase.
Fotos de perfil ficam em `media/`.

`/administracao/` é a moderação do produto (denúncias, suspensões); `/admin/` é o admin do Django para consultar e corrigir dados,
inclusive o histórico de moderação (`Ações de moderação`, só leitura).

## Testes

```bash
python manage.py test
```

## Publicação

Servidor Linux com Python 3.12:

```bash
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
gunicorn config.wsgi --bind 0.0.0.0:$PORT
```

Variáveis de ambiente (ou `.env`): `DJANGO_SECRET_KEY` nova, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS` com o domínio,
`DJANGO_BEHIND_PROXY=True` quando a plataforma termina o HTTPS num proxy, e os `DB_*` do banco.
Confira com `python manage.py check --deploy`.

- Com `DEBUG=False` o site exige HTTPS (redirect, cookies seguros e HSTS de 1 h; aumente depois de validar o domínio).
- Estáticos: servidos pelo WhiteNoise a partir de `staticfiles/` (gerado pelo `collectstatic`).
- Fotos de perfil: servidas pelo Django a partir de `media/`, só para usuários logados. O servidor precisa de disco
  persistente; em plataformas com disco efêmero as fotos somem a cada deploy até o storage ir para o Supabase Storage.
