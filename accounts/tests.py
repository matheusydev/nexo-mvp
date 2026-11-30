import os
import shutil
import tempfile
from io import BytesIO
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

User = get_user_model()
SENHA = "Nexo#Senha2026"


def imagem(formato="PNG", nome="foto.png", tamanho=(10, 10)):
    buffer = BytesIO()
    Image.new("RGB", tamanho, "green").save(buffer, formato)
    return SimpleUploadedFile(nome, buffer.getvalue())


class CadastroTests(TestCase):
    def dados(self, **extra):
        return {"full_name": "Ana Souza", "email": "ana@exemplo.com", "password1": SENHA, "password2": SENHA, **extra}

    def test_cadastro_cria_usuario_autentica_e_redireciona_para_inicio(self):
        resposta = self.client.post(reverse("cadastro"), self.dados(email="Ana@Exemplo.com"))

        self.assertRedirects(resposta, reverse("inicio"))
        usuario = User.objects.get()
        self.assertEqual(usuario.email, "ana@exemplo.com")
        self.assertEqual(usuario.full_name, "Ana Souza")
        self.assertEqual(int(self.client.session["_auth_user_id"]), usuario.pk)

    def test_email_duplicado_sem_diferenciar_maiusculas_e_recusado(self):
        User.objects.create_user("ana@exemplo.com", SENHA, full_name="Ana")

        resposta = self.client.post(reverse("cadastro"), self.dados(email="ANA@exemplo.com"))

        self.assertEqual(resposta.status_code, 200)
        self.assertFormError(resposta.context["form"], "email", "Já existe uma conta com este e-mail.")
        self.assertEqual(User.objects.count(), 1)

    def test_senhas_diferentes_sao_recusadas(self):
        resposta = self.client.post(reverse("cadastro"), self.dados(password2=SENHA + "x"))

        self.assertTrue(resposta.context["form"].has_error("password2", "password_mismatch"))
        self.assertFalse(User.objects.exists())

    def test_senha_com_menos_de_8_caracteres_e_recusada(self):
        resposta = self.client.post(reverse("cadastro"), self.dados(password1="Xy7#a", password2="Xy7#a"))

        self.assertTrue(resposta.context["form"].has_error("password2", "password_too_short"))
        self.assertFalse(User.objects.exists())


class LoginTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user("ana@exemplo.com", SENHA, full_name="Ana Souza")

    def test_login_por_email_sem_diferenciar_maiusculas(self):
        resposta = self.client.post(reverse("login"), {"username": "ANA@exemplo.com", "password": SENHA})

        self.assertRedirects(resposta, reverse("inicio"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.usuario.pk)

    def test_senha_errada_nao_autentica(self):
        resposta = self.client.post(reverse("login"), {"username": "ana@exemplo.com", "password": "errada123"})

        self.assertFormError(resposta.context["form"], None, "E-mail ou senha incorretos.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_usuario_suspenso_nao_entra(self):
        self.usuario.is_suspended = True
        self.usuario.save()

        resposta = self.client.post(reverse("login"), {"username": "ana@exemplo.com", "password": SENHA})

        self.assertTrue(resposta.context["form"].has_error("__all__", "suspended"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_suspenso_com_senha_errada_recebe_erro_generico(self):
        self.usuario.is_suspended = True
        self.usuario.save()

        resposta = self.client.post(reverse("login"), {"username": "ana@exemplo.com", "password": "errada123"})

        self.assertTrue(resposta.context["form"].has_error("__all__", "invalid_login"))

    def test_suspensao_encerra_sessao_ja_aberta(self):
        self.client.force_login(self.usuario)
        self.usuario.is_suspended = True
        self.usuario.save()

        resposta = self.client.get(reverse("inicio"))

        self.assertRedirects(resposta, f"{reverse('login')}?next={reverse('inicio')}")


class AcessoTests(TestCase):
    def test_anonimo_e_redirecionado_para_login(self):
        for nome in ("inicio", "opportunities:list", "applications:activity", "conversations:list",
                     "accounts:profile", "moderation:index"):
            with self.subTest(nome=nome):
                url = reverse(nome)
                self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}",
                                     fetch_redirect_response=False)

    def test_login_e_cadastro_sao_publicos(self):
        for nome in ("login", "cadastro"):
            with self.subTest(nome=nome):
                self.assertEqual(self.client.get(reverse(nome)).status_code, 200)

    def test_logout_por_post_encerra_sessao(self):
        self.client.force_login(User.objects.create_user("ana@exemplo.com", SENHA, full_name="Ana"))

        resposta = self.client.post(reverse("logout"))

        self.assertRedirects(resposta, reverse("login"))
        self.assertNotIn("_auth_user_id", self.client.session)


MEDIA_TESTE = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA_TESTE)
class PerfilTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_TESTE, ignore_errors=True)

    def setUp(self):
        self.ana = User.objects.create_user("ana@exemplo.com", SENHA, full_name="Ana Souza")
        self.bruno = User.objects.create_user("bruno@exemplo.com", SENHA, full_name="Bruno Lima",
                                              headline="Estudante de Design", show_email=False)
        self.client.force_login(self.ana)

    def dados(self, **extra):
        return {
            "full_name": "Ana Souza", "headline": "Estudante de SI", "location": "Natal – RN",
            "bio": "Gosto de projetos reais.", "interests": ["estagios", "projetos"], "availability": "meio_periodo",
            "work_format": "remoto", "skills": "Python, Django, python", "experience": "Monitoria.",
            "education": "", "certifications": "", "portfolio_url": "https://example.com", "linkedin_url": "",
            "github_url": "", "show_email": "on", **extra,
        }

    def editar(self, **extra):
        return self.client.post(reverse("accounts:profile_edit"), self.dados(**extra))

    def test_edicao_salva_e_volta_para_o_perfil(self):
        resposta = self.editar()

        self.assertRedirects(resposta, reverse("accounts:profile"))
        self.ana.refresh_from_db()
        self.assertEqual(self.ana.skills, ["Python", "Django"])
        self.assertEqual(self.ana.interests, ["estagios", "projetos"])
        self.assertEqual((self.ana.availability, self.ana.work_format, self.ana.show_email),
                         ("meio_periodo", "remoto", True))

    def test_area_e_obrigatoria_e_urls_precisam_ser_validas(self):
        form = self.editar(headline="", github_url="nao e url").context["form"]

        self.assertEqual(form.errors["headline"], ["Informe sua área."])
        self.assertIn("github_url", form.errors)

    def test_no_maximo_15_habilidades(self):
        form = self.editar(skills=",".join(f"h{i}" for i in range(16))).context["form"]

        self.assertIn("skills", form.errors)

    def test_foto_valida_substitui_a_anterior(self):
        self.editar(photo=imagem())
        self.ana.refresh_from_db()
        antiga = Path(self.ana.photo.path)

        self.editar(photo=imagem("WEBP", "nova.webp"))

        self.ana.refresh_from_db()
        self.assertTrue(self.ana.photo.name.endswith(".webp"))
        self.assertTrue(Path(self.ana.photo.path).exists())
        self.assertFalse(antiga.exists())

    def test_foto_em_formato_nao_aceito_e_recusada(self):
        form = self.editar(photo=imagem("GIF", "foto.gif")).context["form"]

        self.assertIn("photo", form.errors)

    def test_foto_acima_de_2_mb_e_recusada(self):
        # Ruído não comprime: um PNG de 1000x1000 fica com cerca de 3 MB.
        buffer = BytesIO()
        Image.frombytes("RGB", (1000, 1000), os.urandom(3_000_000)).save(buffer, "PNG")
        grande = SimpleUploadedFile("grande.png", buffer.getvalue())

        form = self.editar(photo=grande).context["form"]

        self.assertEqual(form.errors["photo"], ["A foto pode ter até 2 MB."])

    def test_erro_de_validacao_nao_altera_o_cabecalho(self):
        resposta = self.editar(full_name="Outro Nome", headline="")

        self.assertEqual(resposta.context["usuario"].full_name, "Ana Souza")

    def test_completude_do_perfil_e_progresso_do_feed(self):
        self.editar()

        perfil = self.client.get(reverse("accounts:profile")).context["perfil"]
        feed = self.client.get(reverse("inicio")).context["usuario"]

        # Básicas, apresentação, habilidades e experiências: 4 de 5 obrigatórios (portfólio não conta).
        self.assertEqual(perfil.completude_pct, 80)
        self.assertEqual(feed.perfil_progresso, 80)

    def test_proprio_perfil_por_id_redireciona(self):
        resposta = self.client.get(reverse("accounts:profile_detail", args=[self.ana.pk]))

        self.assertRedirects(resposta, reverse("accounts:profile"))

    def test_email_de_outro_usuario_so_aparece_se_ele_permitir(self):
        url = reverse("accounts:profile_detail", args=[self.bruno.pk])

        self.assertNotContains(self.client.get(url), "bruno@exemplo.com")
        self.bruno.show_email = True
        self.bruno.save()
        self.assertContains(self.client.get(url), "bruno@exemplo.com")

    def test_perfil_inexistente_da_404(self):
        self.assertEqual(self.client.get(reverse("accounts:profile_detail", args=[999])).status_code, 404)
