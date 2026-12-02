import smtplib

from django.core.mail.backends.smtp import EmailBackend as DjangoSMTPBackend


class GmailSMTPSSL(smtplib.SMTP_SSL):
    def login(self, user, password):
        self.ehlo_or_helo_if_needed()
        if "LOGIN" not in self.esmtp_features.get("auth", "").upper().split():
            raise smtplib.SMTPNotSupportedError("O servidor SMTP não anunciou AUTH LOGIN.")

        self.user = user
        self.password = password
        try:
            return self.auth("LOGIN", self.auth_login, initial_response_ok=False)
        finally:
            del self.user
            del self.password


class GmailEmailBackend(DjangoSMTPBackend):
    @property
    def connection_class(self):
        if self.host == "smtp.gmail.com" and self.use_ssl:
            return GmailSMTPSSL
        return super().connection_class
