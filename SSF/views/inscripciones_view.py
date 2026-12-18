import tkinter as tk
import ttkbootstrap as ttk
from config.configuracion import Colores, Tipografias, colores
from controllers.inscripcion_controller import InscripcionController
from views.componentes import Botones, CampoCombo, CampoTexto, Dialogos, Formatos, Formularios, TablaDatos, VistaBase, botones, dialogos, formatos, formularios

class InscripcionesView(VistaBase):

    def __init__(self, master, controlador):
        super().__init__(master, controlador)
        self._talleres = {}
        self._participantes = {}
        self._construir_formulario()
        self._construir_tabla()
        self.cargar_talleres()

    def _construir_formulario(self):
        marco = ttk.Labelframe(self, text='Inscribir participante en un taller', padding=14)
        marco.pack(fill='x')
        self.campo_taller = self._registrar('taller', CampoCombo(marco, 'Taller', (), 'Taller activo en el que se inscribirá a la persona. Si eres voluntario, solo ves tus talleres.', ancho=44))
        self.campo_busqueda = CampoTexto(marco, 'Buscar participante', 'Escribe parte del nombre o del código para filtrar la lista de participantes.', ancho=30)
        self.campo_participante = self._registrar('participante', CampoCombo(marco, 'Participante', (), 'Persona ya registrada en el módulo Participantes que todavía no está en este taller. Si no aparece, regístrala primero allí.', ancho=44))
        formularios.distribuir(marco, [self.campo_taller, self.campo_busqueda, self.campo_participante], columnas=3)
        botones.exito(marco, 'Inscribir', self.inscribir).grid(row=1, column=0, columnspan=3, pady=(10, 0))
        self.campo_taller.al_cambiar(self._al_elegir_taller)
        self.campo_busqueda.al_cambiar(self.refrescar_participantes)

    def _construir_tabla(self):
        tk.Label(self, text='Inscritos en el taller seleccionado', bg=colores.FONDO, fg=colores.MORADO, font=Tipografias.NEGRITA).pack(anchor='w', pady=(18, 6))
        self.tabla = TablaDatos(self, [('codigo', 'Código'), ('nombre', 'Participante'), ('fecha', 'Fecha de inscripción')], [120, 320, 160], al_eliminar=self.quitar)
        self.tabla.pack(fill='both', expand=True)

    def _id_taller(self):
        return self._talleres.get(self.campo_taller.obtener())

    def cargar_talleres(self):
        talleres = self._leer(self.controlador.talleres_activos(), [])
        opciones = []
        for taller in talleres:
            opciones.append((f'{taller.tema} ({formatos.fecha(taller.fecha_inicio)})', taller.id_taller))
        self._talleres = formatos.mapa_unico(opciones)
        self.campo_taller.actualizar_valores(list(self._talleres))
        self._al_elegir_taller()

    def _al_elegir_taller(self):
        self.campo_busqueda.limpiar()
        self.campo_participante.limpiar()
        self.refrescar_participantes()
        self.refrescar_tabla()

    def refrescar_participantes(self):
        disponibles = self._leer(self.controlador.participantes_disponibles(self._id_taller(), self.campo_busqueda.obtener()), [])
        opciones = []
        for participante in disponibles:
            opciones.append((participante.etiqueta, participante.id_participante))
        self._participantes = formatos.mapa_unico(opciones)
        self.campo_participante.actualizar_valores(list(self._participantes))

    def refrescar_tabla(self):
        inscripciones = self._leer(self.controlador.listar(self._id_taller()), [])
        filas = []
        for inscripcion in inscripciones:
            filas.append((inscripcion.id_inscripcion, inscripcion.codigo_participante, inscripcion.nombre_participante, formatos.fecha(inscripcion.fecha_inscripcion)))
        self.tabla.cargar(filas)

    def inscribir(self):
        self._limpiar_errores()
        resultado = self.controlador.inscribir(self._id_taller(), self._participantes.get(self.campo_participante.obtener()))
        if not self._aceptar(resultado):
            return
        self.campo_busqueda.limpiar()
        self.campo_participante.limpiar()
        self.refrescar_participantes()
        self.refrescar_tabla()
        dialogos.informacion('Inscripción registrada', resultado.mensaje)

    def quitar(self, id_inscripcion):
        cantidad = self.controlador.datos_para_quitar(id_inscripcion)
        if not cantidad.exito:
            dialogos.error('No se pudo quitar', cantidad.mensaje)
            return
        aviso = '¿Quitar a este participante del taller?'
        if cantidad.datos:
            aviso += f'\nSe borrarán también sus {cantidad.datos} asistencia(s) registradas.'
        if not dialogos.confirmar_eliminacion(aviso):
            return
        resultado = self.controlador.quitar(id_inscripcion)
        if not resultado.exito:
            dialogos.error('No se pudo quitar', resultado.mensaje)
            return
        self.refrescar_participantes()
        self.refrescar_tabla()
