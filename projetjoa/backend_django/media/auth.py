"""
Authentification par JWT Supabase.
Supabase signe les JWT avec ECC (ES256). On récupère la clé publique via JWKS avec requests (évite SSL verify failed sur macOS).
"""
import jwt
from jwt import PyJWKSet
import requests
from django.conf import settings
from rest_framework import authentication, exceptions

# Cache du JWKS (une seule instance, évite de refetch à chaque requête)
_jwk_set = None


def _get_signing_key(token):
    """Récupère la clé de signature depuis le JWKS Supabase (via requests pour éviter les erreurs SSL sur macOS)."""
    global _jwk_set
    url = getattr(settings, "SUPABASE_URL", "").rstrip("/")
    if not url:
        raise exceptions.AuthenticationFailed("SUPABASE_URL non configuré.")
    jwks_uri = f"{url}/auth/v1/.well-known/jwks.json"

    if _jwk_set is None:
        try:
            resp = requests.get(jwks_uri, timeout=10)
            resp.raise_for_status()
            _jwk_set = PyJWKSet.from_dict(resp.json())
        except requests.RequestException as e:
            raise exceptions.AuthenticationFailed(f"Impossible de récupérer les clés JWKS: {e}")

    # kid dans le header du token (sans vérifier la signature)
    unverified = jwt.get_unverified_header(token)
    kid = unverified.get("kid")
    if not kid:
        raise exceptions.AuthenticationFailed("Token sans kid.")
    # PyJWKSet utilise __getitem__(kid) pour récupérer la clé
    return _jwk_set[kid]


class SupabaseUser:
    """Utilisateur factice pour DRF : is_authenticated = True quand le JWT Supabase est valide."""
    is_authenticated = True
    is_anonymous = False

    def __init__(self, payload):
        self.payload = payload
        self.sub = payload.get("sub", "")


class SupabaseJWTAuthentication(authentication.BaseAuthentication):
    """Lit le Bearer token et vérifie qu'il est un JWT Supabase valide (signature ECC via JWKS)."""

    keyword = "Bearer"

    def authenticate(self, request):
        auth_header = request.META.get("HTTP_AUTHORIZATION")
        if not auth_header or not auth_header.startswith(self.keyword + " "):
            return None

        token = auth_header[len(self.keyword) + 1 :].strip()
        if not token:
            return None

        try:
            signing_key = _get_signing_key(token)
            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=["ES256", "RS256"],
                options={"verify_aud": False},
            )
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed("Token expiré")
        except jwt.InvalidTokenError as e:
            raise exceptions.AuthenticationFailed(f"Token invalide: {e}")
        except KeyError as e:
            raise exceptions.AuthenticationFailed(f"Clé JWKS inconnue: {e}")

        request.supabase_user = payload
        user = SupabaseUser(payload)
        return (user, token)
