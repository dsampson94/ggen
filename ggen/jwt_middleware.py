"""
Channels middleware that:
1. pulls ?token=<JWT> from the WS URL  **or**  "Authorization: Bearer <JWT>"
2. validates it with DRF-SimpleJWT
3. drops the resulting user into scope["user"]
4. if there is **no** valid token, it simply leaves scope["user"]
   untouched so AuthMiddlewareStack can try the session cookie next.
"""

from urllib.parse import parse_qs

from channels.auth import AuthMiddlewareStack
from channels.middleware import BaseMiddleware
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.authentication import JWTStatelessUserAuthentication


class JWTAuthMiddleware(BaseMiddleware):
    """
    JWT validator for WebSockets.
    """
    
    def __init__(self, inner):
        super().__init__(inner)
        self._jwt_auth = JWTStatelessUserAuthentication()

    async def __call__(self, scope, receive, send):
        scope = dict(scope)
        # Scope injection/mutation per this middleware's needs.
        token = self._get_raw_token(scope)

        if token:
            try:
                validated = self._jwt_auth.get_validated_token(token)
                scope["user"] = self._jwt_auth.get_user(validated)
            except Exception:  # bad token, expired, etc.
                scope["user"] = AnonymousUser()

        # If no token we leave scope["user"] alone – the inner
        # AuthMiddlewareStack will try the Django session cookie.
        return await super().__call__(scope, receive, send)

    # ------------------------------------------------------------------ #
    # helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def _get_raw_token(scope) -> str | None:
        # 1) ?token=xxxxx
        qs = parse_qs(scope.get("query_string", b"").decode())
        if "token" in qs:
            return qs["token"][0]

        # 2)  Authorization: Bearer xxxxx
        for header, value in scope.get("headers", []):
            if header == b"authorization" and value.startswith(b"Bearer "):
                return value.split()[1].decode()

        for cookie, value in scope.get("cookies", []):
            if cookie == b"ggen_token":
                return value

        return None


# Convenience wrapper, looks exactly like AuthMiddlewareStack
def JWTAuthMiddlewareStack(inner):
    return JWTAuthMiddleware(AuthMiddlewareStack(inner))
