from datetime import date
from config.configuracion import ReglasNegocio, reglas_negocio
from models.conexion import Conexion, conexion
from utils.validaciones import Validador, validador

class Participante:

    def __init__(self, id_participante, codigo_unico, ci, nombre_completo, fecha_nacimiento, genero, prefijo_telefono, telefono_contacto, titular_telefono, fecha_registro):
        self.id_participante = id_participante
        self.codigo_unico = codigo_unico
        self.ci = ci
        self.nombre_completo = nombre_completo
        self.fecha_nacimiento = fecha_nacimiento
        self.genero = genero
        self.prefijo_telefono = prefijo_telefono
        self.telefono_contacto = telefono_contacto
        self.titular_telefono = titular_telefono
        self.fecha_registro = fecha_registro
        self.edad = validador.calcular_edad(fecha_nacimiento)
        self.categoria_edad = reglas_negocio.categoria_de_edad(self.edad) or 'Sin categoría'
        self.telefono_completo = prefijo_telefono + ' ' + telefono_contacto

class ParticipanteResumen:
    def __init__(self, id_participante, codigo_unico, nombre_completo, talleres):
        self.id_participante = id_participante
        self.codigo_unico = codigo_unico
        self.nombre_completo = nombre_completo
        self.talleres = talleres or 'Sin taller asignado'


class ParticipanteModel:
    PREFIJO_CODIGO = 'PART'
    _COLUMNAS = 'id_participante, codigo_unico, ci, nombre_completo, fecha_nacimiento, genero, prefijo_telefono, telefono_contacto, titular_telefono, fecha_registro'

    def _a_participante(self, fila):
        return Participante(
            fila[0], fila[1], fila[2], fila[3], fila[4],
            fila[5], fila[6], fila[7], fila[8], fila[9]
        )

    def listar(self, texto='', id_usuario=None, id_taller=None):
        patron = f'%{texto.strip()}%'
        sql = f'SELECT DISTINCT p.{self._COLUMNAS.replace(", ", ", p.")} FROM participantes p'
        parametros = [patron, patron, patron]
        if id_usuario is not None or id_taller is not None:
            sql += ' JOIN inscripciones i ON i.id_participante = p.id_participante JOIN talleres t ON t.id_taller = i.id_taller'
        condiciones = ['(p.nombre_completo LIKE %s OR p.codigo_unico LIKE %s OR p.ci LIKE %s)']
        if id_usuario is not None:
            condiciones.append('t.id_usuario = %s')
            parametros.append(id_usuario)
        if id_taller is not None:
            condiciones.append('i.id_taller = %s')
            parametros.append(id_taller)
        sql += ' WHERE ' + ' AND '.join(condiciones)
        sql += ' ORDER BY p.nombre_completo'
        filas = conexion.consultar(sql, parametros)
        return [self._a_participante(fila) for fila in filas]

    def listar_resumen(self, texto='', id_usuario=None, id_taller=None):
        patron = f'%{texto.strip()}%'
        sql = ('SELECT p.id_participante, p.codigo_unico, p.nombre_completo, '
               "COALESCE(GROUP_CONCAT(DISTINCT t.tema ORDER BY t.tema SEPARATOR ' · '), 'Sin taller asignado') "
               'FROM participantes p '
               'LEFT JOIN inscripciones i ON i.id_participante = p.id_participante '
               'LEFT JOIN talleres t ON t.id_taller = i.id_taller ')
        condiciones = ['(p.nombre_completo LIKE %s OR p.codigo_unico LIKE %s)']
        parametros = [patron, patron]
        if id_usuario is not None:
            condiciones.append('t.id_usuario = %s')
            parametros.append(id_usuario)
        if id_taller is not None:
            condiciones.append('i.id_taller = %s')
            parametros.append(id_taller)
        sql += 'WHERE ' + ' AND '.join(condiciones)
        sql += ' GROUP BY p.id_participante, p.codigo_unico, p.nombre_completo ORDER BY p.nombre_completo'
        filas = conexion.consultar(sql, parametros)
        return [ParticipanteResumen(fila[0], fila[1], fila[2], fila[3]) for fila in filas]

    def obtener_por_id(self, id_participante, id_usuario=None):
        sql = f'SELECT p.{self._COLUMNAS.replace(", ", ", p.")} FROM participantes p'
        parametros = [id_participante]
        if id_usuario is not None:
            sql += ' JOIN inscripciones i ON i.id_participante = p.id_participante JOIN talleres t ON t.id_taller = i.id_taller'
        sql += ' WHERE p.id_participante = %s'
        if id_usuario is not None:
            sql += ' AND t.id_usuario = %s'
            parametros.append(id_usuario)
        sql += ' LIMIT 1'
        fila = conexion.consultar_uno(sql, parametros)
        return self._a_participante(fila) if fila else None

    def existe_ci(self, ci, excluir_id=None):
        if excluir_id is None:
            fila = conexion.consultar_uno('SELECT COUNT(*) FROM participantes WHERE ci = %s', (ci,))
        else:
            fila = conexion.consultar_uno('SELECT COUNT(*) FROM participantes WHERE ci = %s AND id_participante <> %s', (ci, excluir_id))
        return fila[0] > 0

    def contar_inscripciones(self, id_participante):
        return conexion.consultar_uno('SELECT COUNT(*) FROM inscripciones WHERE id_participante = %s', (id_participante,))[0]

    def contar(self, id_usuario=None):
        if id_usuario is None:
            fila = conexion.consultar_uno('SELECT COUNT(*) FROM participantes')
        else:
            fila = conexion.consultar_uno(
                'SELECT COUNT(DISTINCT p.id_participante) FROM participantes p '
                'JOIN inscripciones i ON i.id_participante = p.id_participante '
                'JOIN talleres t ON t.id_taller = i.id_taller '
                'WHERE t.id_usuario = %s',
                (id_usuario,)
            )
        return fila[0]

    def crear(self, ci, nombre_completo, fecha_nacimiento, genero, prefijo_telefono, telefono_contacto, titular_telefono, codigo_unico=None):
        if codigo_unico is None:
            codigo_unico = self._generar_codigo()
        resultado = conexion.ejecutar('INSERT INTO participantes (codigo_unico, ci, nombre_completo, fecha_nacimiento, genero, prefijo_telefono, telefono_contacto, titular_telefono, fecha_registro) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)', (codigo_unico, ci, nombre_completo, fecha_nacimiento, genero, prefijo_telefono, telefono_contacto, titular_telefono, date.today()))
        return (resultado.id_generado, codigo_unico)

    def _generar_codigo(self):
        prefijo = f'{self.PREFIJO_CODIGO}-'
        fila = conexion.consultar_uno(
            'SELECT COALESCE(MAX(CAST(SUBSTRING(codigo_unico, %s) AS UNSIGNED)), 0) '
            'FROM participantes WHERE codigo_unico REGEXP %s',
            (len(prefijo) + 1, f'^{prefijo}[0-9]+$')
        )
        return f'{prefijo}{int(fila[0]) + 1:04d}'

    def actualizar(self, id_participante, ci, nombre_completo, fecha_nacimiento, genero, prefijo_telefono, telefono_contacto, titular_telefono):
        conexion.ejecutar('UPDATE participantes SET ci = %s, nombre_completo = %s, fecha_nacimiento = %s, genero = %s, prefijo_telefono = %s, telefono_contacto = %s, titular_telefono = %s WHERE id_participante = %s', (ci, nombre_completo, fecha_nacimiento, genero, prefijo_telefono, telefono_contacto, titular_telefono, id_participante))

    def eliminar(self, id_participante):
        conexion.ejecutar('DELETE FROM participantes WHERE id_participante = %s', (id_participante,))

    def eliminar_con_dependencias(self, id_participante):
        consultas = [
            ('DELETE FROM asistencias WHERE id_inscripcion IN (SELECT id_inscripcion FROM inscripciones WHERE id_participante = %s)', (id_participante,)),
            ('DELETE FROM inscripciones WHERE id_participante = %s', (id_participante,)),
            ('DELETE FROM participantes WHERE id_participante = %s', (id_participante,))
        ]
        conexion.ejecutar_varias(consultas)
