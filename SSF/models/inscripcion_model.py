from datetime import date
from models.conexion import Conexion, conexion

class Inscripcion:

    def __init__(self, id_inscripcion, id_taller, id_participante, fecha_inscripcion, tema_taller, codigo_participante, nombre_participante, id_usuario_responsable):
        self.id_inscripcion = id_inscripcion
        self.id_taller = id_taller
        self.id_participante = id_participante
        self.fecha_inscripcion = fecha_inscripcion
        self.tema_taller = tema_taller
        self.codigo_participante = codigo_participante
        self.nombre_participante = nombre_participante
        self.id_usuario_responsable = id_usuario_responsable

class OpcionParticipante:

    def __init__(self, id_participante, codigo_unico, nombre_completo):
        self.id_participante = id_participante
        self.codigo_unico = codigo_unico
        self.nombre_completo = nombre_completo
        self.etiqueta = codigo_unico + ' · ' + nombre_completo

class InscripcionModel:
    _SELECT = 'SELECT i.id_inscripcion, i.id_taller, i.id_participante, i.fecha_inscripcion, t.tema, p.codigo_unico, p.nombre_completo, t.id_usuario FROM inscripciones i JOIN talleres t ON t.id_taller = i.id_taller JOIN participantes p ON p.id_participante = i.id_participante '

    def _a_inscripcion(self, fila):
        return Inscripcion(fila[0], fila[1], fila[2], fila[3], fila[4], fila[5], fila[6], fila[7])

    def listar(self, texto='', id_taller=None, id_usuario=None):
        patron = f'%{texto.strip()}%'
        condiciones = ['(p.nombre_completo LIKE %s OR p.codigo_unico LIKE %s OR t.tema LIKE %s)']
        parametros = [patron, patron, patron]
        if id_taller is not None:
            condiciones.append('i.id_taller = %s')
            parametros.append(id_taller)
        if id_usuario is not None:
            condiciones.append('t.id_usuario = %s')
            parametros.append(id_usuario)
        sql = self._SELECT + 'WHERE ' + ' AND '.join(condiciones) + ' ORDER BY i.fecha_inscripcion DESC, i.id_inscripcion DESC'
        filas = conexion.consultar(sql, parametros)
        inscripciones = []
        for fila in filas:
            inscripciones.append(self._a_inscripcion(fila))
        return inscripciones

    def obtener_por_id(self, id_inscripcion):
        fila = conexion.consultar_uno(self._SELECT + 'WHERE i.id_inscripcion = %s', (id_inscripcion,))
        return self._a_inscripcion(fila) if fila else None

    def existe(self, id_taller, id_participante):
        fila = conexion.consultar_uno('SELECT COUNT(*) FROM inscripciones WHERE id_taller = %s AND id_participante = %s', (id_taller, id_participante))
        return fila[0] > 0

    def listar_participantes_disponibles(self, id_taller, texto=''):
        patron = f'%{texto.strip()}%'
        filas = conexion.consultar('SELECT p.id_participante, p.codigo_unico, p.nombre_completo FROM participantes p WHERE (p.nombre_completo LIKE %s OR p.codigo_unico LIKE %s) AND NOT EXISTS (SELECT 1 FROM inscripciones i WHERE i.id_participante = p.id_participante AND i.id_taller = %s) ORDER BY p.nombre_completo', (patron, patron, id_taller))
        participantes = []
        for fila in filas:
            participantes.append(OpcionParticipante(fila[0], fila[1], fila[2]))
        return participantes

    def contar_asistencias(self, id_inscripcion):
        return conexion.consultar_uno('SELECT COUNT(*) FROM asistencias WHERE id_inscripcion = %s', (id_inscripcion,))[0]

    def contar(self, id_usuario=None):
        if id_usuario is None:
            fila = conexion.consultar_uno('SELECT COUNT(*) FROM inscripciones')
        else:
            fila = conexion.consultar_uno('SELECT COUNT(*) FROM inscripciones i JOIN talleres t ON t.id_taller = i.id_taller WHERE t.id_usuario = %s', (id_usuario,))
        return fila[0]

    def contar_por_taller(self, id_usuario=None):
        sql = 'SELECT t.id_taller, t.tema, COUNT(i.id_inscripcion) FROM talleres t LEFT JOIN inscripciones i ON i.id_taller = t.id_taller '
        parametros = ()
        if id_usuario is not None:
            sql += 'WHERE t.id_usuario = %s '
            parametros = (id_usuario,)
        sql += 'GROUP BY t.id_taller, t.tema ORDER BY COUNT(i.id_inscripcion) DESC, t.tema'
        filas = conexion.consultar(sql, parametros)
        resultado = []
        for id_taller, tema, total in filas:
            resultado.append((id_taller, tema, total))
        return resultado

    def inscribir(self, id_taller, id_participante):
        resultado = conexion.ejecutar('INSERT INTO inscripciones (id_taller, id_participante, fecha_inscripcion) VALUES (%s, %s, %s)', (id_taller, id_participante, date.today()))
        return resultado.id_generado

    def eliminar(self, id_inscripcion):
        conexion.ejecutar('DELETE FROM inscripciones WHERE id_inscripcion = %s', (id_inscripcion,))

    def eliminar_con_asistencias(self, id_inscripcion):
        consultas = [
            ('DELETE FROM asistencias WHERE id_inscripcion = %s', (id_inscripcion,)),
            ('DELETE FROM inscripciones WHERE id_inscripcion = %s', (id_inscripcion,))
        ]
        conexion.ejecutar_varias(consultas)
