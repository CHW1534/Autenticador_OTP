from fastapi import FastAPI, HTTPException, BackgroundTasks
from models import EmailSchema, VerifySchema
from otp import crear_otp, validar_otp
from email_ser import enviar_codigo_email
from db.db import init_db, init_verified_table, is_email_verified

app = FastAPI()

init_db()
init_verified_table()


@app.post("/solicitar-codigo")
async def solicitar_codigo(datos: EmailSchema, background_tasks: BackgroundTasks):

    if is_email_verified(datos.email):
        raise HTTPException(
            status_code=400,
            detail="Este correo ya está verificado"
        )

    codigo = crear_otp(datos.email)
    background_tasks.add_task(enviar_codigo_email, datos.email, codigo)

    return {"message": "Código enviado exitosamente"}


@app.post("/verificar-codigo")
async def verificar_codigo(datos: VerifySchema):
    valido, mensaje = validar_otp(datos.email, datos.codigo)

    if not valido:
        raise HTTPException(status_code=400, detail=mensaje)

    return {
        "status": "success",
        "message": mensaje
    }
