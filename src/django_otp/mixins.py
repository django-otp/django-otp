from django.contrib.auth.mixins import AccessMixin
from django.contrib.auth.views import redirect_to_login

from django_otp import user_has_device
from django_otp.conf import settings


class OTPRequiredMixin(AccessMixin):
    """
    Verify that the current user is :term:`verified`. Mirrors
    :func:`~django_otp.decorators.otp_required` for class-based views.

    Set ``if_configured = True`` to allow authenticated users who have no
    confirmed OTP devices.
    """

    if_configured = False

    def get_login_url(self):
        return self.login_url or settings.OTP_LOGIN_URL

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if not (
            user.is_verified()
            or (
                self.if_configured
                and user.is_authenticated
                and not user_has_device(user)
            )
        ):
            if self.raise_exception:
                return self.handle_no_permission()
            return redirect_to_login(
                request.get_full_path(),
                self.get_login_url(),
                self.get_redirect_field_name(),
            )
        return super().dispatch(request, *args, **kwargs)
