from flask import request, jsonify, current_app
from functools import wraps
import jwt
import requests as http_requests

def _get_supabase_public_keys(supabase_url):
    """Supabase se ES256 public keys fetch karo"""
    jwks_url = f"{supabase_url}/auth/v1/.well-known/jwks.json"
    response = http_requests.get(jwks_url, timeout=10)
    return response.json()['keys']

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # 1. Header se token nikalo
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            print(f"🔑 Authorization header received: {auth_header[:30]}...")
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({"status": "failed", "error": "Invalid Authorization header format"}), 401

        if not token:
            return jsonify({"status": "failed", "error": "Access token is missing"}), 401

        try:
            supabase_url = current_app.config.get("SUPABASE_URL")

            if not supabase_url:
                return jsonify({"status": "failed", "error": "Server config error: SUPABASE_URL missing"}), 500

            # 2. ES256 public keys fetch karo Supabase se
            public_keys = _get_supabase_public_keys(supabase_url)
            print(f"🔑 Fetched {len(public_keys)} public key(s) from Supabase")

            payload = None
            last_error = None

            # 3. Har key try karo decode ke liye
            for key_data in public_keys:
                try:
                    public_key = jwt.algorithms.ECAlgorithm.from_jwk(key_data)
                    payload = jwt.decode(
                        token,
                        public_key,
                        algorithms=["ES256"],
                        audience="authenticated"
                    )
                    print(f"✅ Token decoded successfully! User: {payload.get('email')}")
                    break  # decode ho gaya — loop band karo
                except Exception as e:
                    last_error = e
                    continue

            if payload is None:
                print(f"❌ All keys failed. Last error: {last_error}")
                raise last_error

            # 4. User info request mein set karo
            request.user_id = payload.get("sub")
            request.user_email = payload.get("email")

            if not request.user_id:
                return jsonify({"status": "failed", "error": "User ID missing in token payload"}), 401

        except jwt.ExpiredSignatureError:
            return jsonify({"status": "failed", "error": "Token has expired. Please login again"}), 401
        except jwt.InvalidTokenError as e:
            return jsonify({"status": "failed", "error": f"Invalid token: {str(e)}"}), 401
        except Exception as e:
            return jsonify({"status": "failed", "error": f"Auth Error: {str(e)}"}), 401

        return f(*args, **kwargs)
    return decorated