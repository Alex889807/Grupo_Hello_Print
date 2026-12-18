import os
from pathlib import Path

class Rutas:
    RAIZ = Path(__file__).resolve().parent.parent
    IMAGENES = RAIZ / 'resources' / 'imagenes'
    LOGO = IMAGENES / 'logo_ssf.png'
    FONDO_LOGIN = IMAGENES / 'fondo_manos.jpg'

class ConfiguracionBaseDatos:
    HOST = os.getenv('SGP_DB_HOST', 'localhost')
    PUERTO = int(os.getenv('SGP_DB_PORT', '3306'))
    USUARIO = os.getenv('SGP_DB_USER', 'root')
    CLAVE = os.getenv('SGP_DB_PASSWORD', '')
    NOMBRE = 'sgp_violencia'
    CODIFICACION = 'utf8mb4'

    def parametros_conexion(self):
        return {'host': self.HOST, 'port': self.PUERTO, 'user': self.USUARIO, 'password': self.CLAVE, 'database': self.NOMBRE, 'charset': self.CODIFICACION}

class Colores:
    MORADO = '#73077F'
    MORADO_OSCURO = '#56055F'
    MORADO_SUAVE = '#8A2B96'
    TURQUESA = '#07A0A8'
    GRIS = '#818185'
    FONDO = '#F6F2F8'
    BLANCO = '#FFFFFF'
    LINEA = '#E2D5E7'
    TEXTO = '#3B3B40'
    TEXTO_SUAVE = '#A9A9AE'
    FILA_ALTERNA = '#F3EAF6'
    ERROR = '#D64550'
    ERROR_TEXTO = '#F02849'
    ERROR_FONDO = '#FFEBEE'
    ADVERTENCIA = '#E8A317'
    ROL_ADMINISTRADOR = MORADO
    ROL_COORDINADOR = '#707278'
    ROL_VOLUNTARIO = '#07A0A8'

    def color_de_rol(self, rol):
        if rol == 'Administrador':
            return self.ROL_ADMINISTRADOR
        return self.ROL_COORDINADOR if rol == 'Coordinador' else self.ROL_VOLUNTARIO

class Tipografias:
    NORMAL = ('Segoe UI', 10)
    NEGRITA = ('Segoe UI', 10, 'bold')
    PEQUENA = ('Segoe UI', 9)
    TITULO = ('Segoe UI', 18, 'bold')
    TITULO_GRANDE = ('Segoe UI', 22, 'bold')

class Textos:
    NOMBRE_APP = 'SGP-Violencia'
    ORGANIZACION = 'Solidaridad Sin Fronteras Bolivia'
    TITULO_VENTANA = 'SGP-Violencia · Solidaridad Sin Fronteras Bolivia'
    DESCRIPCION = 'Sistema de gestión de talleres, voluntarios, participantes y asistencias del Área de Prevención de Violencia.'
    LEMA = '“Construyendo un mundo más solidario y equitativo”'
    SUBTITULOS = {'Inicio': 'Resumen general del área', 'Talleres': 'Planificación y seguimiento de los talleres de prevención', 'Participantes': 'Registro y búsqueda de participantes', 'Inscripciones': 'Inscripción de participantes en los talleres', 'Asistencia': 'Control de asistencia por sesión', 'Reportes': 'Estadísticas del Área de Prevención de Violencia', 'Usuarios': 'Administración de usuarios y seguridad', 'Auditoría': 'Registro de actividad y seguridad del sistema'}

class ReglasNegocio:
    ROL_ADMINISTRADOR = 'Administrador'
    ROL_COORDINADOR = 'Coordinador'
    ROL_VOLUNTARIO = 'Voluntario'
    ROLES = ['Administrador', 'Coordinador', 'Voluntario']
    ESTADOS_TALLER = ['Activo', 'Inactivo']
    ESTADOS_ASISTENCIA = ['Presente', 'Ausente', 'Justificado']
    GENEROS = ['Masculino', 'Femenino', 'Otro']
    TITULARES_TELEFONO = ['Participante', 'Madre', 'Padre', 'Tutor']
    EDAD_MINIMA = 13
    EDAD_MAXIMA = 100
    CATEGORIAS_EDAD = [('Adolescentes', 13, 17), ('Jóvenes', 18, 28), ('Adultos', 29, 60), ('Adultos mayores', 61, 100)]
    LONGITUD_MINIMA_CONTRASENA = 6
    MAX_INTENTOS_RECUPERACION = 3
    PREFIJOS_TELEFONICOS = ['+591', '+54', '+55', '+56', '+57', '+51', '+52', '+593', '+595', '+598', '+58', '+34', '+1']
    PREFIJO_POR_DEFECTO = '+591'

    def categoria_de_edad(self, edad):
        for nombre, minima, maxima in self.CATEGORIAS_EDAD:
            if minima <= edad <= maxima:
                return nombre
        return None
configuracion_base_datos = ConfiguracionBaseDatos()
colores = Colores()
reglas_negocio = ReglasNegocio()
