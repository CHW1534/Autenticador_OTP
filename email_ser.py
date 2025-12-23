import smtplib
from email.mime.text import MIMEText
from config import CORREO_ORIGEN, CONTRASENA_APP
def enviar_codigo_email(email, codigo):
    try:
        msg = MIMEText("Tu código de verificación es: " + codigo)
        msg["Subject"] = "Código de Verificación"
        msg["From"] = f"Sistema de Registro <{CORREO_ORIGEN}>"
        msg["To"] = email

        with smtplib.SMTP("smtp.gmail.com", 587, timeout=10) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.login(CORREO_ORIGEN, CONTRASENA_APP)
            smtp.send_message(msg)

    except Exception as e:
        # En producción: log a archivo o Sentry
        print("Error enviando correo:", e)
