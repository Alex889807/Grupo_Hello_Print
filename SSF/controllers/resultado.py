from models.conexion import ErrorBaseDatos
from models.auditoria_model import AuditoriaModel
from models.usuario_model import Usuario


class ResultadoOperacion:

    def __init__(self, exito=False, mensaje="", errores=None, datos=None):
        self.exito = exito
        self.mensaje = mensaje
        self.errores = errores if errores is not None else {}
        self.datos = datos

    def correcto(self, mensaje="", datos=None):
        return ResultadoOperacion(True, mensaje, {}, datos)

    def fallido(self, mensaje):
        return ResultadoOperacion(False, mensaje, {}, None)

    def con_errores(self, errores):
        return ResultadoOperacion(False, "Revisa los campos marcados.", errores, None)

    def desde_validaciones(self, validaciones):
        errores = {}
        datos = {}
        for campo, validacion in validaciones.items():
            if not validacion.valido:
                errores[campo] = validacion.mensaje
            else:
                datos[campo] = validacion.valor
        if errores:
            return self.con_errores(errores)
        return self.correcto(datos=datos)

    def error_de(self, campo):
        return self.errores.get(campo, "")


resultado_operacion = ResultadoOperacion()


class ControladorConSesion:

    MSG_SOLO_COORDINADOR = "Solo el coordinador o administrador puede realizar esta acción."
    MSG_SOLO_ADMINISTRADOR = "Solo el Administrador puede realizar esta acción."
    MSG_SIN_PERMISO = "No tienes permiso para trabajar con ese taller."

    def __init__(self, usuario):
        self.usuario = usuario
        self.es_coordinador = usuario.rol == "Coordinador"
        self.es_administrador = usuario.rol == "Administrador"
        self.es_supervisor = self.es_administrador or self.es_coordinador
        self.es_operativo = usuario.rol in ("Coordinador", "Voluntario")
        self._auditoria = AuditoriaModel()

    def registrar_auditoria(self, accion, resultado="Exitoso"):
        self._auditoria.registrar(
            self.usuario.id_usuario,
            self.usuario.nombre,
            self.usuario.correo,
            accion,
            resultado
        )

    def _exigir_administrador(self):
        if self.es_administrador:
            return None
        return resultado_operacion.fallido(self.MSG_SOLO_ADMINISTRADOR)

    def _exigir_coordinador(self):
        if self.es_coordinador:
            return None
        return resultado_operacion.fallido("Solo el Coordinador puede realizar esta acción.")

    def _exigir_coordinador_o_admin(self):
        if self.es_supervisor:
            return None
        return resultado_operacion.fallido(self.MSG_SOLO_COORDINADOR)

    def _exigir_operativo(self):
        if self.es_operativo:
            return None
        return resultado_operacion.fallido("Esta función está reservada al Coordinador y al Voluntario.")

    def _ambito(self):
        if self.es_supervisor:
            return None
        return self.usuario.id_usuario
