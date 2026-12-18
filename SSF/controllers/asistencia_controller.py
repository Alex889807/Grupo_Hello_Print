from models.conexion import ErrorBaseDatos

from datetime import date
from config.configuracion import reglas_negocio
from controllers.resultado import ControladorConSesion, resultado_operacion
from models.asistencia_model import AsistenciaModel
from models.taller_model import TallerModel

class AsistenciaController(ControladorConSesion):

    def __init__(self, usuario, modelo=None, modelo_talleres=None):
        super().__init__(usuario)
        self._modelo = modelo or AsistenciaModel()
        self._talleres = modelo_talleres or TallerModel()

    def _taller_accesible(self, id_taller):
        taller = self._talleres.obtener_por_id(id_taller)
        if taller is None:
            return False
        return self.usuario.rol == 'Voluntario' and taller.id_usuario == self.usuario.id_usuario

    def _exigir_voluntario(self):
        if self.usuario.rol == 'Voluntario':
            return None
        return resultado_operacion.fallido('La toma de asistencia está reservada al Voluntario responsable del taller.')

    def _validar_sesion(self, id_taller, fecha):
        errores = {}
        if id_taller is None:
            errores['taller'] = 'Selecciona un taller.'
        elif not self._taller_accesible(id_taller):
            errores['taller'] = self.MSG_SIN_PERMISO
        if fecha is None:
            errores['fecha'] = 'Selecciona la fecha de la sesión.'
        elif fecha > date.today():
            errores['fecha'] = 'No se puede registrar asistencia de una fecha futura.'
        elif id_taller is not None and self._taller_accesible(id_taller):
            if not self._modelo.fecha_dentro_del_taller(id_taller, fecha):
                errores['fecha'] = 'La fecha debe estar dentro del periodo del taller.'
        return resultado_operacion.con_errores(errores) if errores else None

    def talleres_activos(self):
        try:
            negado = self._exigir_voluntario()
            if negado:
                return negado
            return resultado_operacion.correcto(datos=self._talleres.listar(solo_activos=True, id_usuario=self._ambito()))
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def cargar_sesion(self, id_taller, fecha):
        try:
            negado = self._exigir_voluntario()
            if negado:
                return negado
            fallo = self._validar_sesion(id_taller, fecha)
            if fallo:
                return fallo
            return resultado_operacion.correcto(datos=self._modelo.listar_sesion(id_taller, fecha))
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def marcar(self, id_taller, fecha, id_inscripcion, estado):
        try:
            negado = self._exigir_voluntario()
            if negado:
                return negado
            fallo = self._validar_sesion(id_taller, fecha)
            if fallo:
                return fallo
            if estado not in reglas_negocio.ESTADOS_ASISTENCIA:
                return resultado_operacion.fallido('El estado de asistencia no es válido.')
            try:
                self._modelo.guardar_sesion(id_taller, fecha, {id_inscripcion: estado})
            except ValueError as error:
                return resultado_operacion.fallido(str(error))
            self.registrar_auditoria('Registro o modificación de asistencia')
            return resultado_operacion.correcto('Asistencia registrada.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def limpiar_marca(self, id_taller, fecha, id_inscripcion):
        try:
            negado = self._exigir_voluntario()
            if negado:
                return negado
            fallo = self._validar_sesion(id_taller, fecha)
            if fallo:
                return fallo
            self._modelo.eliminar_registro(id_inscripcion, fecha)
            self.registrar_auditoria('Eliminación de marca de asistencia')
            return resultado_operacion.correcto('Marca de asistencia borrada.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)
