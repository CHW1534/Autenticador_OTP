import os
from dotenv import load_dotenv

load_dotenv()

CORREO_ORIGEN: str = os.getenv("CORREO_ORIGEN", "")
CONTRASENA_APP: str = os.getenv("CONTRASENA_APP", "")

if CORREO_ORIGEN is None or CORREO_ORIGEN == "":
    raise RuntimeError("CORREO_ORIGEN no está configurado")

if CONTRASENA_APP is None or CONTRASENA_APP == "":
    raise RuntimeError("CONTRASENA_APP no está configurada")


TIEMPO_EXPIRACION_MIN = 10
MAX_INTENTOS = 3
