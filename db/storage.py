verificaciones_pendientes = {}

def guardar_otp(email, codigo, expira):
    verificaciones_pendientes[email] = {
        "codigo": codigo,
        "expira": expira,
        "intentos": 0
    }

def obtener_otp(email):
    return verificaciones_pendientes.get(email)

def incrementar_intentos(email):
    verificaciones_pendientes[email]["intentos"] += 1

def eliminar_otp(email):
    verificaciones_pendientes.pop(email, None)
