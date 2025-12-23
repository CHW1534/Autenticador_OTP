# Aute — API de verificación de correo (OTP)

Pequeña API en **FastAPI** para:

1) **Solicitar** un código OTP (6 dígitos) por email.
2) **Verificar** el código, con expiración y límite de intentos.

La API guarda el estado en **SQLite** (`auth.db`).

---

## Requisitos

- **Python 3.10+** (recomendado).
- Acceso a un servidor SMTP (por defecto, **Gmail**).

---

## Instalación (paso a paso)

> En los comandos de abajo, asumo que estás dentro de la carpeta `Aute/` (donde están `main.py`, `requirements.txt`, etc.).

### 1) Crear y activar un entorno virtual

**macOS / Linux**

```bash
python -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Instalar dependencias

Instala los requisitos del proyecto y **Uvicorn** (servidor ASGI) para ejecutar FastAPI:

```bash
pip install -r requirements.txt
pip install "uvicorn[standard]"
```

---

## Configuración (.env)

Esta API carga variables de entorno desde un archivo **`.env`** (se lee automáticamente al importar `config.py`).

1) Crea tu archivo `.env` a partir del ejemplo:

```bash
cp .env.example .env
```

2) Edita `.env` y define:

- `CORREO_ORIGEN`: correo desde el que se enviarán los OTP.
- `CONTRASENA_APP`: contraseña de aplicación (por ejemplo, en Gmail).

Ejemplo:

```env
CORREO_ORIGEN=tu_correo@gmail.com
CONTRASENA_APP=tu_contrasena_de_aplicacion
MAX_INTENTOS=3
TIEMPO_EXPIRACION_MIN=10
```

### Gmail (nota importante)

Si usas Gmail, normalmente necesitas:

- Tener **2FA** activado.
- Crear una **contraseña de aplicación** (App Password) para SMTP.

> **Seguridad:** no compartas ni subas tu `.env` a GitHub. Este repo incluye un `.gitignore` para evitarlo.

---

## Ejecutar el servidor

Desde la carpeta `Aute/`:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Luego abre:

- Documentación interactiva (Swagger): `http://localhost:8000/docs`
- Documentación alternativa: `http://localhost:8000/redoc`

---

## Endpoints

### 1) Solicitar código

**POST** `/solicitar-codigo`

Body (JSON):

```json
{ "email": "cliente@correo.com" }
```

Respuesta exitosa:

```json
{ "message": "Código enviado exitosamente" }
```

Errores típicos:

- `400` si el correo ya está verificado:

```json
{ "detail": "Este correo ya está verificado" }
```

Ejemplo con `curl`:

```bash
curl -X POST http://localhost:8000/solicitar-codigo \
  -H "Content-Type: application/json" \
  -d '{"email":"cliente@correo.com"}'
```

---

### 2) Verificar código

**POST** `/verificar-codigo`

Body (JSON):

```json
{ "email": "cliente@correo.com", "codigo": "123456" }
```

Respuesta exitosa:

```json
{ "status": "success", "message": "Correo verificado correctamente" }
```

Errores típicos (`400`):

- `No hay código pendiente`
- `Código expirado`
- `Código incorrecto`
- `Demasiados intentos`

Ejemplo con `curl`:

```bash
curl -X POST http://localhost:8000/verificar-codigo \
  -H "Content-Type: application/json" \
  -d '{"email":"cliente@correo.com","codigo":"123456"}'
```

---

## Base de datos (SQLite)

El proyecto usa un archivo **SQLite** llamado `auth.db`.

Tablas:

- `verificaciones_email`:
  - `email` (PK)
  - `codigo` (OTP)
  - `expira` (ISO datetime)
  - `intentos` (contador)
- `clientes_verificados`:
  - `email` (PK)
  - `verificado_en` (ISO datetime)

> Nota: `DB_NAME = "auth.db"` es una ruta relativa. Si ejecutas el servidor desde otra carpeta, el archivo se creará allí.

---

## Configuración de expiración e intentos

Los valores se leen desde el `.env` (si están definidos) y, si no, se usan los valores por defecto:

- `TIEMPO_EXPIRACION_MIN` (por defecto: 10)
- `MAX_INTENTOS` (por defecto: 3)

---

## Estructura del proyecto

```text
Aute/
├─ main.py            # Endpoints FastAPI
├─ models.py          # Esquemas Pydantic
├─ otp.py             # Lógica OTP (crear / validar)
├─ email_ser.py       # Envío SMTP del código
├─ config.py          # Carga de variables de entorno
├─ requirements.txt   # Dependencias
└─ db/
   ├─ db.py           # SQLite (tablas y consultas)
   └─ storage.py      # (Legacy) almacenamiento en memoria (no usado actualmente)
```

---

## Solución de problemas

### `RuntimeError: CORREO_ORIGEN no está configurado`

- Asegúrate de que existe un `.env` en la carpeta `Aute/`.
- Verifica que `CORREO_ORIGEN` y `CONTRASENA_APP` están definidos.

### No llegan correos

- Revisa spam.
- Si usas Gmail: confirma que estás usando **App Password** y que tu cuenta permite SMTP.
- Asegúrate de que tu red no bloquee el puerto `587`.

### El servidor crea `auth.db` en otra carpeta

- Ejecuta Uvicorn desde `Aute/`.
- Alternativamente, cambia `DB_NAME` en `db/db.py` para usar una ruta absoluta.

---

## Notas de seguridad (recomendado para producción)

- **Nunca** subas `.env` ni credenciales a un repositorio.
- Considera **hash** del OTP en BD (en vez de guardarlo en texto plano).
- Añade **rate limiting** por IP/email.
- Usa un proveedor de email transaccional (SendGrid, SES, etc.) y colas (Celery/RQ) para envíos.
