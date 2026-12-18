import csv
from models.conexion import ErrorBaseDatos
from controllers.resultado import ControladorConSesion, resultado_operacion
from models.asistencia_model import AsistenciaModel
from models.inscripcion_model import InscripcionModel
from models.participante_model import ParticipanteModel
from models.taller_model import TallerModel


class ResumenPanel:
    def __init__(self, talleres_activos, participantes, inscripciones, porcentaje_asistencia):
        self.talleres_activos = talleres_activos
        self.participantes = participantes
        self.inscripciones = inscripciones
        self.porcentaje_asistencia = porcentaje_asistencia


class FilaReporte:
    def __init__(self, id_taller, tema, voluntario, inscritos, presentes, ausentes, justificados):
        self.id_taller = id_taller
        self.tema = tema
        self.voluntario = voluntario
        self.inscritos = inscritos
        self.presentes = presentes
        self.ausentes = ausentes
        self.justificados = justificados
        self.registros = presentes + ausentes + justificados
        self.porcentaje_asistencia = presentes * 100 / inscritos if inscritos else None


class FilaSesion:
    def __init__(self, numero, fecha, inscritos, presentes, ausentes, justificados):
        self.numero = numero
        self.fecha = fecha
        self.inscritos = inscritos
        self.presentes = presentes
        self.ausentes = ausentes
        self.justificados = justificados
        self.porcentaje_asistencia = presentes * 100 / inscritos if inscritos else None


class ReporteController(ControladorConSesion):
    def __init__(self, usuario, talleres=None, participantes=None, inscripciones=None, asistencias=None):
        super().__init__(usuario)
        self._talleres = talleres or TallerModel()
        self._participantes = participantes or ParticipanteModel()
        self._inscripciones = inscripciones or InscripcionModel()
        self._asistencias = asistencias or AsistenciaModel()

    def formatear_porcentaje(self, valor):
        return '—' if valor is None else f'{valor:.2f}%'

    def resumen_panel(self):
        try:
            ambito = self._ambito()
            estados = self._asistencias.contar_por_estado(id_usuario=ambito)
            registros = sum(estados.values())
            porcentaje = estados['Presente'] * 100 / registros if registros else None
            return resultado_operacion.correcto(datos=ResumenPanel(
                talleres_activos=self._talleres.contar_activos(ambito),
                participantes=self._participantes.contar(ambito),
                inscripciones=self._inscripciones.contar(ambito),
                porcentaje_asistencia=porcentaje))
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def talleres_para_reportes(self):
        negado = self._exigir_coordinador_o_admin()
        if negado:
            return negado
        try:
            return resultado_operacion.correcto(datos=self._talleres.listar())
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def resumen_sesiones(self, id_taller):
        negado = self._exigir_coordinador_o_admin()
        if negado:
            return negado
        if id_taller is None:
            return resultado_operacion.con_errores({'taller': 'Selecciona un taller.'})
        try:
            taller = self._talleres.obtener_por_id(id_taller)
            if taller is None:
                return resultado_operacion.fallido('El taller seleccionado ya no existe.')
            inscritos = self._talleres.contar_inscripciones(id_taller)
            registros = self._asistencias.resumen_por_sesion(id_taller)
            filas = []
            for numero, registro in enumerate(registros, start=1):
                fecha, presentes, ausentes, justificados = registro
                filas.append(FilaSesion(numero, fecha, inscritos, presentes, ausentes, justificados))
            return resultado_operacion.correcto(datos={'taller': taller, 'inscritos': inscritos, 'sesiones': filas})
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def exportar_sesiones_csv(self, ruta, id_taller):
        resultado = self.resumen_sesiones(id_taller)
        if not resultado.exito:
            return resultado
        datos = resultado.datos
        try:
            with open(ruta, 'w', newline='', encoding='utf-8-sig') as archivo:
                escritor = csv.writer(archivo)
                escritor.writerow(['Taller', datos['taller'].tema])
                escritor.writerow(['Sesión', 'Fecha', 'Inscritos (N)', 'Presentes (A(t))', 'Ausentes', 'Justificados', 'Asistencia (%)'])
                for fila in datos['sesiones']:
                    escritor.writerow([
                        fila.numero, fila.fecha.strftime('%d/%m/%Y'), fila.inscritos,
                        fila.presentes, fila.ausentes, fila.justificados,
                        '' if fila.porcentaje_asistencia is None else f'{fila.porcentaje_asistencia:.2f}'
                    ])
        except OSError as error:
            return resultado_operacion.fallido(f'No se pudo guardar el archivo: {error.strerror}')
        return resultado_operacion.correcto('El reporte de asistencia por sesión se exportó correctamente.')
