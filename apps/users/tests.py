from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()
PASSWORD = 'senha-forte-123'


class SignUpTests(TestCase):
    url = reverse('users:signup')

    def post(self, **overrides):
        data = {
            'username': 'maria',
            'email': 'maria@example.com',
            'password1': PASSWORD,
            'password2': PASSWORD,
        }
        data.update(overrides)
        return self.client.post(self.url, data)

    def test_signup_creates_user_logs_in_and_goes_to_book_list(self):
        response = self.post()

        self.assertRedirects(response, reverse('library:book-list'))
        user = User.objects.get(username='maria')
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

    def test_email_is_required(self):
        response = self.post(email='')
        self.assertTrue(response.context['form'].errors.get('email'))
        self.assertFalse(User.objects.exists())

    def test_email_must_be_unique_ignoring_case(self):
        User.objects.create_user(username='ana', email='maria@example.com', password=PASSWORD)
        response = self.post(email='MARIA@example.com')
        self.assertIn('Este e-mail já está em uso.', response.context['form'].errors['email'])


class LoginLogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='maria', email='maria@example.com', password=PASSWORD,
        )

    def test_custom_user_logs_in_with_email(self):
        self.assertEqual(User.USERNAME_FIELD, 'email')
        response = self.client.post(reverse('users:login'), {
            'username': 'maria@example.com', 'password': PASSWORD,
        })
        self.assertRedirects(response, reverse('library:book-list'))

    def test_email_login_ignores_letter_case(self):
        response = self.client.post(reverse('users:login'), {
            'username': 'Maria@Example.com', 'password': PASSWORD,
        })
        self.assertRedirects(response, reverse('library:book-list'))

    def test_wrong_password_is_rejected(self):
        response = self.client.post(reverse('users:login'), {
            'username': 'maria@example.com', 'password': 'errada',
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_goes_to_login_page(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('users:logout'))
        self.assertRedirects(response, reverse('users:login'))
        self.assertNotIn('_auth_user_id', self.client.session)


class HeaderTests(TestCase):
    """The header lives in base.html and changes with the login state."""

    def test_visitor_sees_login_and_signup_links(self):
        response = self.client.get(reverse('users:login'))
        self.assertContains(response, 'Entrar</a>')
        self.assertContains(response, 'Cadastre-se</a>')
        self.assertNotContains(response, 'Sair</button>')

    def test_logged_in_user_sees_name_and_logout_button(self):
        user = User.objects.create_user(username='maria', email='maria@example.com', password=PASSWORD)
        self.client.force_login(user)
        response = self.client.get(reverse('library:book-list'))
        self.assertContains(response, '<span class="site-nav-user">maria</span>', html=True)
        self.assertContains(response, 'Sair</button>')
        self.assertContains(response, f'action="{reverse("users:logout")}"')
        self.assertNotContains(response, 'Cadastre-se</a>')
