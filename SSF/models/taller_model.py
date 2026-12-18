from datetime import date, time
from models.conexion import Conexion, conexion

class Taller:

    def __init__(self, id_taller, id_usuario, tema, fecha_registro, fecha_inicio, fecha_finalizacion, lugar, estado, nombre_responsable='', hora_inicio=None, hora_finalizacion=None):
        self.id_taller = id_taller
        self.id_usuario = id_usuario
        self.tema = tema
        self.fecha_registro = fecha_registro
        self.fecha_inicio = fecha_inicio
        self.fecha_finalizacion = fecha_finalizacion
        self.lugar = lugar
        self.estado = estado
        self.esta_activo = estado == 'Activo'
        self.nombre_responsable = nombre_responsable
        self.hora_inicio = hora_inicio
        self.hora_finalizacion = hora_finalizacion

class TallerModel:
    _SELECT = 'SELECT t.id_taller, t.id_usuario, t.tema, t.fecha_registro, t.fecha_inicio, t.fecha_finalizacion, t.lugar, t.estado, u.nombre, t.hora_inicio, t.hora_finalizacion FROM talleres t JOIN usuarios u ON u.id_usuario = t.id_usuario '

    def _a_taller(self, fila):
        return Taller(id_taller=fila[0], id_usuario=fila[1], tema=fila[2], fecha_registro=fila[3], fecha_inicio=fila[4], fecha_finalizacion=fila[5], lugar=fila[6], estado=fila[7], nombre_responsable=fila[8], hora_inicio=fila[9], hora_finalizacion=fila[10])

    def listar(self, texto='', id_usuario=None, solo_activos=False):
        condiciones = ['(t.tema LIKE %s OR t.lugar LIKE %s)']
        patron = f'%{texto.strip()}%'
        parametros = [patron, patron]
        if id_usuario is not None:
            condiciones.append('t.id_usuario = %s')
            parametros.append(id_usuario)
        if solo_activos:
            condiciones.append("t.estado = 'Activo'")
        sql = self._SELECT + 'WHERE ' + ' AND '.join(condiciones) + ' ORDER BY t.fecha_inicio DESC, t.tema'
        filas = conexion.consultar(sql, parametros)
        talleres = []
        for fila in filas:
            talleres.append(self._a_taller(fila))
        return talleres

    def obtener_por_id(self, id_taller):
        fila = conexion.consultar_uno(self._SELECT + 'WHERE t.id_taller = %s', (id_taller,))
        return self._a_taller(fila) if fila else None

    def pertenece_a_usuario(self, id_taller, id_usuario):
        fila = conexion.consultar_uno('SELECT COUNT(*) FROM talleres WHERE id_taller = %s AND id_usuario = %s', (id_taller, id_usuario))
        return fila[0] > 0

    def contar_activos(self, id_usuario=None):
        if id_usuario is None:
            fila = conexion.consultar_uno("SELECT COUNT(*) FROM talleres WHERE estado = 'Activo'")
        else:
            fila = conexion.consultar_uno("SELECT COUNT(*) FROM talleres WHERE estado = 'Activo' AND id_usuario = %s", (id_usuario,))
        return fila[0]

    def contar_inscripciones(self, id_taller):
        return conexion.consultar_uno('SELECT COUNT(*) FROM inscripciones WHERE id_taller = %s', (id_taller,))[0]

    def crear(self, id_usuario, tema, fecha_inicio, fecha_finalizacion, lugar, estado='Activo', hora_inicio=None, hora_finalizacion=None):
        resultado = conexion.ejecutar('INSERT INTO talleres (id_usuario, tema, fecha_registro, fecha_inicio, fecha_finalizacion, lugar, estado, hora_inicio, hora_finalizacion) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)', (id_usuario, tema, date.today(), fecha_inicio, fecha_finalizacion, lugar, estado, hora_inicio, hora_finalizacion))
        return resultado.id_generado

    def actualizar(self, id_taller, id_usuario, tema, fecha_inicio, fecha_finalizacion, lugar, estado, hora_inicio=None, hora_finalizacion=None):
        conexion.ejecutar('UPDATE talleres SET id_usuario = %s, tema = %s, fecha_inicio = %s, fecha_finalizacion = %s, lugar = %s, estado = %s, hora_inicio = %s, hora_finalizacion = %s WHERE id_taller = %s', (id_usuario, tema, fecha_inicio, fecha_finalizacion, lugar, estado, hora_inicio, hora_finalizacion, id_taller))

    def cambiar_estado(self, id_taller, estado):
        conexion.ejecutar('UPDATE talleres SET estado = %s WHERE id_taller = %s', (estado, id_taller))
