from datetime import date
from controllers.resultado import ControladorConSesion, ResultadoOperacion, resultado_operacion
from models.conexion import ErrorBaseDatos
from models.inscripcion_model import InscripcionModel
from models.taller_model import Taller, TallerModel
from models.usuario_model import Usuario

class InscripcionController(ControladorConSesion):
    MSG_YA_INSCRITO = 'Este participante ya está inscrito en ese taller.'

    def __init__(self, usuario, modelo=None, modelo_talleres=None):
        super().__init__(usuario)
        self._modelo = modelo or InscripcionModel()
        self._talleres = modelo_talleres or TallerModel()

    def _taller_accesible(self, id_taller):
        taller = self._talleres.obtener_por_id(id_taller)
        if taller is None:
            return None
        if not self.es_coordinador and taller.id_usuario != self.usuario.id_usuario:
            return None
        return taller

    def talleres_activos(self):
        try:
            negado = self._exigir_operativo()
            if negado:
                return negado
            talleres = self._talleres.listar(solo_activos=True, id_usuario=self._ambito())
            disponibles = []
            for taller in talleres:
                if taller.fecha_finalizacion >= date.today():
                    disponibles.append(taller)
            return resultado_operacion.correcto(datos=disponibles)
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def participantes_disponibles(self, id_taller, texto=''):
        try:
            negado = self._exigir_operativo()
            if negado:
                return negado
            if id_taller is None or self._taller_accesible(id_taller) is None:
                return resultado_operacion.correcto(datos=[])
            return resultado_operacion.correcto(datos=self._modelo.listar_participantes_disponibles(id_taller, texto))
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def listar(self, id_taller):
        try:
            negado = self._exigir_operativo()
            if negado:
                return negado
            if id_taller is None or self._taller_accesible(id_taller) is None:
                return resultado_operacion.correcto(datos=[])
            return resultado_operacion.correcto(datos=self._modelo.listar(id_taller=id_taller))
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def inscribir(self, id_taller, id_participante):
        try:
            negado = self._exigir_operativo()
            if negado:
                return negado
            errores = {}
            if id_taller is None:
                errores['taller'] = 'Selecciona un taller.'
            if id_participante is None:
                errores['participante'] = 'Selecciona un participante.'
            if errores:
                return resultado_operacion.con_errores(errores)
            taller = self._taller_accesible(id_taller)
            if taller is None:
                return resultado_operacion.con_errores({'taller': self.MSG_SIN_PERMISO})
            if not taller.esta_activo:
                return resultado_operacion.con_errores({'taller': 'Solo se puede inscribir en talleres activos.'})
            if taller.fecha_finalizacion < date.today():
                return resultado_operacion.con_errores({'taller': 'No se pueden agregar inscripciones a un taller finalizado.'})
            if self._modelo.existe(id_taller, id_participante):
                return resultado_operacion.con_errores({'participante': self.MSG_YA_INSCRITO})
            try:
                self._modelo.inscribir(id_taller, id_participante)
            except ErrorBaseDatos as error:
                if error.es_duplicado:
                    return resultado_operacion.con_errores({'participante': self.MSG_YA_INSCRITO})
                raise
            self.registrar_auditoria('Inscripción de participante en taller')
            return resultado_operacion.correcto('Participante inscrito correctamente.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def _inscripcion_accesible(self, id_inscripcion):
        inscripcion = self._modelo.obtener_por_id(id_inscripcion)
        if inscripcion is None:
            return (None, resultado_operacion.fallido('La inscripción ya no existe.'))
        if not self.es_coordinador and inscripcion.id_usuario_responsable != self.usuario.id_usuario:
            return (None, resultado_operacion.fallido(self.MSG_SIN_PERMISO))
        return (inscripcion, None)

    def datos_para_quitar(self, id_inscripcion):
        try:
            negado = self._exigir_operativo()
            if negado:
                return negado
            _, fallo = self._inscripcion_accesible(id_inscripcion)
            if fallo:
                return fallo
            return resultado_operacion.correcto(datos=self._modelo.contar_asistencias(id_inscripcion))
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def quitar(self, id_inscripcion):
        try:
            negado = self._exigir_operativo()
            if negado:
                return negado
            _, fallo = self._inscripcion_accesible(id_inscripcion)
            if fallo:
                return fallo
            self._modelo.eliminar_con_asistencias(id_inscripcion)
            self.registrar_auditoria('Eliminación de inscripción')
            return resultado_operacion.correcto('Inscripción eliminada.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)
