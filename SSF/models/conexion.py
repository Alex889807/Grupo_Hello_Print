import mysql.connector
from mysql.connector import Error as ErrorMySQL
from config.configuracion import configuracion_base_datos


class ErrorBaseDatos(Exception):

    DUPLICADO = 1062
    FILA_REFERENCIADA = 1451
    REFERENCIA_INEXISTENTE = 1452
    CHECK_VIOLADO = 3819
    ACCESO_DENEGADO = 1045
    BASE_INEXISTENTE = 1049
    SIN_CONEXION = (2002, 2003, 2013)

    def __init__(self, mensaje, codigo=None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo
        self.es_duplicado = codigo == self.DUPLICADO
        self.tiene_relaciones = codigo == self.FILA_REFERENCIADA


class ResultadoEscritura:

    def __init__(self, id_generado=0, filas_afectadas=0):
        self.id_generado = id_generado
        self.filas_afectadas = filas_afectadas


def convertir_error_mysql(error):
    codigo = getattr(error, 'errno', None)

    if codigo in ErrorBaseDatos.SIN_CONEXION:
        mensaje = 'No se pudo conectar con MySQL. Verifica que esté encendido en XAMPP.'
    elif codigo == ErrorBaseDatos.DUPLICADO:
        mensaje = 'Ya existe un registro con esos datos.'
    elif codigo == ErrorBaseDatos.FILA_REFERENCIADA:
        mensaje = 'No se puede eliminar porque tiene información relacionada.'
    elif codigo == ErrorBaseDatos.REFERENCIA_INEXISTENTE:
        mensaje = 'El registro relacionado ya no existe.'
    elif codigo == ErrorBaseDatos.CHECK_VIOLADO:
        mensaje = 'Los datos no cumplen una regla de la base de datos.'
    elif codigo == ErrorBaseDatos.ACCESO_DENEGADO:
        mensaje = 'MySQL rechazó el usuario o la contraseña. Revisa la configuración.'
    elif codigo == ErrorBaseDatos.BASE_INEXISTENTE:
        mensaje = 'No existe la base de datos sgp_violencia. Importa el SQL en phpMyAdmin.'
    else:
        mensaje = 'Ocurrió un error en la base de datos: ' + str(error)

    return ErrorBaseDatos(mensaje, codigo)


class Conexion:

    def _abrir(self):
        try:
            datos = configuracion_base_datos.parametros_conexion()
            return mysql.connector.connect(
                host=datos['host'],
                port=datos['port'],
                user=datos['user'],
                password=datos['password'],
                database=datos['database'],
                charset=datos['charset'],
                connection_timeout=5,
                autocommit=False
            )
        except ErrorMySQL as error:
            raise convertir_error_mysql(error)

    def verificar(self):
        conexion_mysql = self._abrir()
        conexion_mysql.close()

    def consultar(self, sql, parametros=()):
        conexion_mysql = self._abrir()
        cursor = conexion_mysql.cursor()
        try:
            cursor.execute(sql, tuple(parametros))
            return cursor.fetchall()
        except ErrorMySQL as error:
            raise convertir_error_mysql(error)
        finally:
            cursor.close()
            conexion_mysql.close()

    def consultar_uno(self, sql, parametros=()):
        filas = self.consultar(sql, parametros)
        if filas:
            return filas[0]
        return None

    def ejecutar(self, sql, parametros=()):
        return self.ejecutar_varias([(sql, parametros)])

    def ejecutar_varias(self, consultas):
        conexion_mysql = self._abrir()
        cursor = conexion_mysql.cursor()
        resultado = ResultadoEscritura()

        try:
            for consulta in consultas:
                sql = consulta[0]
                parametros = consulta[1]
                cursor.execute(sql, tuple(parametros))
                resultado.id_generado = cursor.lastrowid or 0
                resultado.filas_afectadas += cursor.rowcount
            conexion_mysql.commit()
            return resultado
        except ErrorMySQL as error:
            conexion_mysql.rollback()
            raise convertir_error_mysql(error)
        except Exception:
            conexion_mysql.rollback()
            raise
        finally:
            cursor.close()
            conexion_mysql.close()


conexion = Conexion()
