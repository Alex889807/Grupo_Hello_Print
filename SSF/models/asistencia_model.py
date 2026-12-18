from datetime import date, datetime, time
from config.configuracion import ReglasNegocio, reglas_negocio
from models.conexion import Conexion, conexion

class AsistenciaInscrito:

    def __init__(self, id_inscripcion, id_participante, codigo_unico, nombre_completo, estado, id_asistencia):
        self.id_inscripcion = id_inscripcion
        self.id_participante = id_participante
        self.codigo_unico = codigo_unico
        self.nombre_completo = nombre_completo
        self.estado = estado
        self.id_asistencia = id_asistencia
        self.registrado = estado is not None

class RegistroAsistencia:

    def __init__(self, id_asistencia, id_inscripcion, fecha_sesion, estado, id_taller, tema_taller, codigo_participante, nombre_participante, id_usuario_responsable):
        self.id_asistencia = id_asistencia
        self.id_inscripcion = id_inscripcion
        self.fecha_sesion = fecha_sesion
        self.fecha = fecha_sesion.date()
        self.estado = estado
        self.id_taller = id_taller
        self.tema_taller = tema_taller
        self.codigo_participante = codigo_participante
        self.nombre_participante = nombre_participante
        self.id_usuario_responsable = id_usuario_responsable

class AsistenciaModel:

    def _inicio_del_dia(self, fecha):
        return datetime.combine(fecha, time.min)

    def fecha_dentro_del_taller(self, id_taller, fecha):
        fila = conexion.consultar_uno('SELECT COUNT(*) FROM talleres WHERE id_taller = %s AND %s BETWEEN fecha_inicio AND fecha_finalizacion', (id_taller, fecha))
        return bool(fila and fila[0] > 0)

    def listar_sesion(self, id_taller, fecha):
        filas = conexion.consultar('SELECT i.id_inscripcion, p.id_participante, p.codigo_unico, p.nombre_completo, a.estado, a.id_asistencia FROM inscripciones i JOIN participantes p ON p.id_participante = i.id_participante LEFT JOIN asistencias a ON a.id_inscripcion = i.id_inscripcion AND DATE(a.fecha_sesion) = %s WHERE i.id_taller = %s ORDER BY p.nombre_completo', (fecha, id_taller))
        inscritos = []
        for fila in filas:
            inscritos.append(AsistenciaInscrito(fila[0], fila[1], fila[2], fila[3], fila[4], fila[5]))
        return inscritos

    def guardar_sesion(self, id_taller, fecha, estados):
        for estado in estados.values():
            if estado not in reglas_negocio.ESTADOS_ASISTENCIA:
                raise ValueError(f'Estado de asistencia no válido: {estado}')
        existentes = self._registros_del_dia(id_taller, fecha)
        consultas = []
        for id_inscripcion in estados:
            if id_inscripcion not in existentes:
                raise ValueError('Hay inscripciones que no pertenecen a este taller.')
        for id_inscripcion, estado in estados.items():
            id_asistencia = existentes[id_inscripcion]
            if id_asistencia is None:
                consultas.append((
                    'INSERT INTO asistencias (id_inscripcion, fecha_sesion, estado) VALUES (%s, %s, %s)',
                    (id_inscripcion, self._inicio_del_dia(fecha), estado)
                ))
            else:
                consultas.append((
                    'UPDATE asistencias SET estado = %s WHERE id_asistencia = %s',
                    (estado, id_asistencia)
                ))
        if consultas:
            conexion.ejecutar_varias(consultas)
        return len(estados)

    def eliminar_registro(self, id_inscripcion, fecha):
        conexion.ejecutar('DELETE FROM asistencias WHERE id_inscripcion = %s AND DATE(fecha_sesion) = %s', (id_inscripcion, fecha))

    def _registros_del_dia(self, id_taller, fecha):
        filas = conexion.consultar('SELECT i.id_inscripcion, a.id_asistencia FROM inscripciones i LEFT JOIN asistencias a ON a.id_inscripcion = i.id_inscripcion AND DATE(a.fecha_sesion) = %s WHERE i.id_taller = %s', (fecha, id_taller))
        registros = {}
        for id_inscripcion, id_asistencia in filas:
            registros[id_inscripcion] = id_asistencia
        return registros

    def listar_historial(self, texto='', id_taller=None, desde=None, hasta=None, id_usuario=None):
        patron = f'%{texto.strip()}%'
        condiciones = ['(p.nombre_completo LIKE %s OR p.codigo_unico LIKE %s)']
        parametros = [patron, patron]
        if id_taller is not None:
            condiciones.append('t.id_taller = %s')
            parametros.append(id_taller)
        if desde is not None:
            condiciones.append('DATE(a.fecha_sesion) >= %s')
            parametros.append(desde)
        if hasta is not None:
            condiciones.append('DATE(a.fecha_sesion) <= %s')
            parametros.append(hasta)
        if id_usuario is not None:
            condiciones.append('t.id_usuario = %s')
            parametros.append(id_usuario)
        sql = 'SELECT a.id_asistencia, a.id_inscripcion, a.fecha_sesion, a.estado, t.id_taller, t.tema, p.codigo_unico, p.nombre_completo, t.id_usuario FROM asistencias a JOIN inscripciones i ON i.id_inscripcion = a.id_inscripcion JOIN talleres t ON t.id_taller = i.id_taller JOIN participantes p ON p.id_participante = i.id_participante WHERE ' + ' AND '.join(condiciones) + ' ORDER BY a.fecha_sesion DESC, p.nombre_completo'
        filas = conexion.consultar(sql, parametros)
        registros = []
        for fila in filas:
            registros.append(RegistroAsistencia(fila[0], fila[1], fila[2], fila[3], fila[4], fila[5], fila[6], fila[7], fila[8]))
        return registros

    def contar_por_estado(self, id_usuario=None, id_taller=None):
        condiciones = []
        parametros = []
        if id_usuario is not None:
            condiciones.append('t.id_usuario = %s')
            parametros.append(id_usuario)
        if id_taller is not None:
            condiciones.append('t.id_taller = %s')
            parametros.append(id_taller)
        donde = ' WHERE ' + ' AND '.join(condiciones) if condiciones else ''
        filas = conexion.consultar('SELECT a.estado, COUNT(*) FROM asistencias a JOIN inscripciones i ON i.id_inscripcion = a.id_inscripcion JOIN talleres t ON t.id_taller = i.id_taller' + donde + ' GROUP BY a.estado', parametros)
        conteo = {}
        for estado in reglas_negocio.ESTADOS_ASISTENCIA:
            conteo[estado] = 0
        for estado, total in filas:
            conteo[estado] = total
        return conteo

    def resumen_por_sesion(self, id_taller):
        sql = ("SELECT DATE(a.fecha_sesion), "
               "SUM(CASE WHEN a.estado = 'Presente' THEN 1 ELSE 0 END), "
               "SUM(CASE WHEN a.estado = 'Ausente' THEN 1 ELSE 0 END), "
               "SUM(CASE WHEN a.estado = 'Justificado' THEN 1 ELSE 0 END) "
               "FROM asistencias a "
               "JOIN inscripciones i ON i.id_inscripcion = a.id_inscripcion "
               "WHERE i.id_taller = %s "
               "GROUP BY DATE(a.fecha_sesion) ORDER BY DATE(a.fecha_sesion)")
        filas = conexion.consultar(sql, (id_taller,))
        resultado = []
        for fecha_sesion, presentes, ausentes, justificados in filas:
            resultado.append((fecha_sesion, int(presentes or 0), int(ausentes or 0), int(justificados or 0)))
        return resultado
