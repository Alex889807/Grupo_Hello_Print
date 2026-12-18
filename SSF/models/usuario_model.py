from models.conexion import Conexion, conexion

class Usuario:

    def __init__(self, id_usuario, nombre, correo, rol, debe_cambiar_contrasena=False, intentos_recuperacion=0, contrasena_hash='', codigo_recuperacion_hash='', activo=True):
        self.id_usuario = id_usuario
        self.nombre = nombre
        self.correo = correo
        self.rol = rol
        self.es_administrador = rol == 'Administrador'
        self.es_coordinador = rol == 'Coordinador'
        self.activo = bool(activo)
        self.debe_cambiar_contrasena = debe_cambiar_contrasena
        self.intentos_recuperacion = intentos_recuperacion
        self.contrasena_hash = contrasena_hash
        self.codigo_recuperacion_hash = codigo_recuperacion_hash

class UsuarioModel:
    _COLUMNAS_PUBLICAS = 'id_usuario, nombre, correo, rol, debe_cambiar_contrasena, intentos_recuperacion, activo'
    _COLUMNAS_CON_CREDENCIALES = _COLUMNAS_PUBLICAS + ', contrasena, codigo_recuperacion_hash'

    def _a_usuario(self, fila):
        usuario = Usuario(id_usuario=fila[0], nombre=fila[1], correo=fila[2], rol=fila[3], debe_cambiar_contrasena=bool(fila[4]), intentos_recuperacion=fila[5], activo=bool(fila[6]))
        if len(fila) > 7:
            usuario.contrasena_hash = fila[7]
            usuario.codigo_recuperacion_hash = fila[8]
        return usuario

    def buscar_por_correo(self, correo):
        fila = conexion.consultar_uno(f'SELECT {self._COLUMNAS_CON_CREDENCIALES} FROM usuarios WHERE correo = %s', (correo,))
        return self._a_usuario(fila) if fila else None

    def obtener_con_credenciales(self, id_usuario):
        fila = conexion.consultar_uno(f'SELECT {self._COLUMNAS_CON_CREDENCIALES} FROM usuarios WHERE id_usuario = %s', (id_usuario,))
        return self._a_usuario(fila) if fila else None

    def obtener_por_id(self, id_usuario):
        fila = conexion.consultar_uno(f'SELECT {self._COLUMNAS_PUBLICAS} FROM usuarios WHERE id_usuario = %s', (id_usuario,))
        return self._a_usuario(fila) if fila else None

    def listar(self, texto=''):
        patron = f'%{texto.strip()}%'
        filas = conexion.consultar(f'SELECT {self._COLUMNAS_PUBLICAS} FROM usuarios WHERE nombre LIKE %s OR correo LIKE %s ORDER BY rol, nombre', (patron, patron))
        usuarios = []
        for fila in filas:
            usuarios.append(self._a_usuario(fila))
        return usuarios

    def listar_voluntarios(self):
        filas = conexion.consultar(f"SELECT {self._COLUMNAS_PUBLICAS} FROM usuarios WHERE rol = 'Voluntario' AND activo = 1 ORDER BY nombre")
        usuarios = []
        for fila in filas:
            usuarios.append(self._a_usuario(fila))
        return usuarios

    def contar(self):
        return conexion.consultar_uno('SELECT COUNT(*) FROM usuarios')[0]

    def contar_coordinadores(self):
        return conexion.consultar_uno("SELECT COUNT(*) FROM usuarios WHERE rol = 'Coordinador'")[0]

    def contar_administradores(self):
        return conexion.consultar_uno("SELECT COUNT(*) FROM usuarios WHERE rol = 'Administrador'")[0]

    def contar_activos_por_rol(self, rol):
        return conexion.consultar_uno('SELECT COUNT(*) FROM usuarios WHERE rol = %s AND activo = 1', (rol,))[0]

    def crear(self, nombre, correo, rol, contrasena_hash, codigo_recuperacion_hash, debe_cambiar_contrasena=True):
        resultado = conexion.ejecutar('INSERT INTO usuarios (nombre, correo, contrasena, rol, codigo_recuperacion_hash, debe_cambiar_contrasena) VALUES (%s, %s, %s, %s, %s, %s)', (nombre, correo, contrasena_hash, rol, codigo_recuperacion_hash, debe_cambiar_contrasena))
        return resultado.id_generado

    def actualizar_datos(self, id_usuario, nombre, correo, rol):
        conexion.ejecutar('UPDATE usuarios SET nombre = %s, correo = %s, rol = %s WHERE id_usuario = %s', (nombre, correo, rol, id_usuario))

    def cambiar_contrasena(self, id_usuario, contrasena_hash, debe_cambiar_contrasena):
        conexion.ejecutar('UPDATE usuarios SET contrasena = %s, debe_cambiar_contrasena = %s, intentos_recuperacion = 0 WHERE id_usuario = %s', (contrasena_hash, debe_cambiar_contrasena, id_usuario))

    def cambiar_codigo_recuperacion(self, id_usuario, codigo_hash):
        conexion.ejecutar('UPDATE usuarios SET codigo_recuperacion_hash = %s, intentos_recuperacion = 0 WHERE id_usuario = %s', (codigo_hash, id_usuario))

    def registrar_intento_fallido(self, id_usuario):
        conexion.ejecutar('UPDATE usuarios SET intentos_recuperacion = intentos_recuperacion + 1 WHERE id_usuario = %s', (id_usuario,))
        filas = conexion.consultar('SELECT intentos_recuperacion FROM usuarios WHERE id_usuario = %s', (id_usuario,))
        return filas[0][0] if filas else 0

    def reiniciar_intentos(self, id_usuario):
        conexion.ejecutar('UPDATE usuarios SET intentos_recuperacion = 0 WHERE id_usuario = %s', (id_usuario,))

    def cambiar_estado(self, id_usuario, activo):
        conexion.ejecutar('UPDATE usuarios SET activo = %s WHERE id_usuario = %s', (bool(activo), id_usuario))
