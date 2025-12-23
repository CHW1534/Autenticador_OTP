import string
import secrets
from datetime import datetime, timedelta
from config import TIEMPO_EXPIRACION_MIN, MAX_INTENTOS
from db.db import (
    save_verification,
    get_verification,
    increment_attempts,
    delete_verification,
    save_verified_email,
    is_email_verified
)


def generar_otp():
    return "".join(secrets.choice(string.digits) for _ in range(6))


def crear_otp(email: str):
    # 1. Si ya está verificado, no generar OTP
    if is_email_verified(email):
        raise ValueError("El correo ya está verificado")

    codigo = generar_otp()
    expira = (datetime.now() + timedelta(minutes=TIEMPO_EXPIRACION_MIN)).isoformat()

    save_verification(
        email=email,
        codigo=codigo,
        expira=expira,
        intentos=0
    )

    return codigo


def validar_otp(email: str, codigo_usuario: str):
    registro = get_verification(email)

    if not registro:
        return False, "No hay código pendiente"

    # Convertir fecha
    expira = datetime.fromisoformat(registro["expira"])

    # 1. Expiración
    if datetime.now() > expira:
        delete_verification(email)
        return False, "Código expirado"

    # 2. Código incorrecto
    if codigo_usuario != registro["codigo"]:
        increment_attempts(email)

        if registro["intentos"] + 1 >= MAX_INTENTOS:
            delete_verification(email)
            return False, "Demasiados intentos"

        return False, "Código incorrecto"

    # 3. Éxito
    delete_verification(email)
    save_verified_email(email)

    return True, "Correo verificado correctamente"
