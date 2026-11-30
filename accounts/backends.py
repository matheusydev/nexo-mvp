from django.contrib.auth.backends import ModelBackend


class SuspensionAwareBackend(ModelBackend):
    """Login por e-mail (USERNAME_FIELD) que recusa usuários suspensos.

    user_can_authenticate também é usado por get_user, então suspender um
    usuário encerra as sessões que ele já tinha abertas.
    """

    def user_can_authenticate(self, user):
        return super().user_can_authenticate(user) and not user.is_suspended
