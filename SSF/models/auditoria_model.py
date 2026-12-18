from datetime import date, datetime
from models.conexion import Conexion, conexion

class AuditoriaModel:

    def registrar(self, id_usuario, usuario, correo, accion, resultado='Exitoso'):
        conexion.ejecutar('INSERT INTO auditoria (id_usuario, usuario, correo, accion, resultado, fecha, hora) VALUES (%s, %s, %s, %s, %s, %s, %s)', (id_usuario, usuario[:90], correo[:150], accion[:255], resultado, date.today(), datetime.now().time().replace(microsecond=0)))

    def listar(self, limite=500):
        return conexion.consultar('SELECT id_auditoria, usuario, correo, accion, resultado, fecha, hora FROM auditoria ORDER BY fecha DESC, hora DESC, id_auditoria DESC LIMIT %s', (limite,))
