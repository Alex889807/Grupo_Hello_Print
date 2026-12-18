import tkinter as tk
from datetime import date, datetime, time, timedelta
import ttkbootstrap as ttk
from config.configuracion import Colores, ReglasNegocio, colores, reglas_negocio
from controllers.taller_controller import TallerController
from views.componentes import BarraBusqueda, BotonesEdicion, CampoCombo, CampoFecha, CampoTexto, Dialogos, Formatos, Formularios, TablaDatos, VistaBase, dialogos, formatos, formularios

class TalleresView(VistaBase):

    def __init__(self, master, controlador):
        super().__init__(master, controlador)
        self._id_edicion = None
        self._voluntarios = {}
        if controlador.es_coordinador:
            self._notebook = ttk.Notebook(self)
            self._notebook.pack(fill='both', expand=True, padx=8, pady=8)
            self._tab_registro = ttk.Frame(self._notebook, padding=10)
            self._tab_busqueda = ttk.Frame(self._notebook, padding=10)
            self._notebook.add(self._tab_registro, text='Registrar taller')
            self._notebook.add(self._tab_busqueda, text='Buscar talleres')
            self._construir_formulario(self._tab_registro)
            self._construir_tabla(self._tab_busqueda)
            self._notebook.select(self._tab_busqueda)
        else:
            self._notebook = None
            self._construir_tabla(self)
        self.refrescar()

    def _construir_formulario(self, parent):
        marco = ttk.Labelframe(parent, text='Datos del taller', padding=14)
        marco.pack(fill='x')
        self.campo_tema = self._registrar('tema', CampoTexto(marco, 'Tema', 'Nombre del taller de prevención. Ej.: «Prevención en el Noviazgo».', max_longitud=150))
        self.campo_lugar = self._registrar('lugar', CampoTexto(marco, 'Lugar', 'Dónde se dictará: unidad educativa, sede, plaza, sala virtual, etc.', max_longitud=150))
        self.campo_responsable = self._registrar('responsable', CampoCombo(marco, 'Voluntario responsable', (), 'Persona voluntaria que dictará este taller. Solo aparecen usuarios con rol Voluntario (se crean en el módulo Usuarios).'))
        self.campo_inicio = self._registrar('fecha_inicio', CampoFecha(marco, 'Fecha de inicio', 'No se permiten fechas anteriores al día de hoy. Si eliges una fecha futura, el taller quedará Programado automáticamente.', minima=date.today()))
        self.campo_fin = self._registrar('fecha_fin', CampoFecha(marco, 'Fecha de finalización', 'Día en que termina el taller. No puede ser anterior a la fecha de inicio.'))
        self.campo_hora_inicio = self._registrar('hora_inicio', CampoTexto(marco, 'Hora inicial (HH:MM)', 'Usa el formato de 24 horas, por ejemplo 09:00.', max_longitud=5))
        self.campo_hora_fin = self._registrar('hora_fin', CampoTexto(marco, 'Hora final (HH:MM)', 'Debe ser posterior a la hora inicial.', max_longitud=5))
        self.campo_estado = self._registrar('estado', CampoCombo(marco, 'Estado', reglas_negocio.ESTADOS_TALLER, '«Activo»: permite preparar inscripciones. La etapa se calcula con las fechas: Programado, En curso o Finalizado. «Inactivo»: taller archivado o suspendido.'))
        formularios.distribuir(marco, [self.campo_tema, self.campo_lugar, self.campo_responsable, self.campo_inicio, self.campo_fin, self.campo_estado], columnas=3)
        self.campo_hora_inicio.grid(row=2, column=0, sticky='new', padx=10, pady=6)
        self.campo_hora_fin.grid(row=2, column=1, sticky='new', padx=10, pady=6)
        marco.columnconfigure(0, weight=1, uniform='campos_hora')
        marco.columnconfigure(1, weight=1, uniform='campos_hora')
        self.botones = BotonesEdicion(marco, 'Crear taller', self.guardar, self.cancelar_edicion)
        self.botones.grid(row=4, column=0, columnspan=3, pady=(10, 0))
        self._restablecer_formulario()

    def _construir_tabla(self, parent):
        cabecera = ttk.Frame(parent)
        cabecera.pack(fill='x', pady=(16, 6))
        self.busqueda = BarraBusqueda(cabecera, self._al_buscar)
        self.busqueda.pack(side='left')
        coordinador = self.controlador.es_coordinador
        self.tabla = TablaDatos(parent, [('tema', 'Tema'), ('inicio', 'Inicio'), ('fin', 'Finalización'), ('hora_inicio', 'Hora inicial'), ('hora_fin', 'Hora final'), ('lugar', 'Lugar'), ('voluntario', 'Voluntario'), ('estado', 'Estado')], [190, 85, 90, 85, 85, 130, 140, 75], al_editar=self.editar if coordinador else None, al_eliminar=self.archivar if coordinador else None)
        self.tabla.definir_etiqueta('inactivo', texto=colores.TEXTO_SUAVE)
        self.tabla.definir_etiqueta('programado', texto=colores.MORADO)
        self.tabla.definir_etiqueta('finalizado', texto=colores.TEXTO_SUAVE)
        self.tabla.pack(fill='both', expand=True)

    def _al_buscar(self, texto):
        self.refrescar()

    def _formatear_hora(self, hora):
        if hora is None:
            return '-'
        if isinstance(hora, timedelta):
            segundos = int(hora.total_seconds())
            horas = segundos // 3600
            minutos = (segundos % 3600) // 60
            return f'{horas:02d}:{minutos:02d}'
        if isinstance(hora, time):
            return hora.strftime('%H:%M')
        return str(hora)[:5]

    def _etapa_taller(self, taller):
        hoy = date.today()
        if hoy < taller.fecha_inicio:
            return 'Programado'
        if hoy > taller.fecha_finalizacion:
            return 'Finalizado'
        return 'En curso'

    def refrescar(self):
        talleres = self._leer(self.controlador.listar(self.busqueda.texto()), [])
        filas = []
        etiquetas = []
        for taller in talleres:
            hora_inicio = self._formatear_hora(taller.hora_inicio)
            hora_fin = self._formatear_hora(taller.hora_finalizacion)
            etapa = self._etapa_taller(taller)
            if taller.esta_activo:
                estado_visible = etapa
            elif etapa == 'Programado':
                estado_visible = 'Cancelado'
            else:
                estado_visible = 'Inactivo'
            filas.append((taller.id_taller, taller.tema, formatos.fecha(taller.fecha_inicio), formatos.fecha(taller.fecha_finalizacion), hora_inicio, hora_fin, taller.lugar, taller.nombre_responsable, estado_visible))
            if not taller.esta_activo:
                etiquetas.append('inactivo')
            elif etapa == 'Programado':
                etiquetas.append('programado')
            elif etapa == 'Finalizado':
                etiquetas.append('finalizado')
            else:
                etiquetas.append(None)
        self.tabla.cargar(filas, etiquetas)
        if self.controlador.es_coordinador:
            voluntarios = self._leer(self.controlador.listar_voluntarios(), [])
            opciones = []
            for voluntario in voluntarios:
                opciones.append((f'{voluntario.nombre} ({voluntario.correo})', voluntario.id_usuario))
            self._voluntarios = formatos.mapa_unico(opciones)
            self.campo_responsable.actualizar_valores(list(self._voluntarios))

    def _restablecer_formulario(self):
        self.campo_tema.limpiar()
        self.campo_lugar.limpiar()
        self.campo_responsable.limpiar()
        self.campo_estado.establecer('Activo')
        self.campo_estado.limpiar_error()
        self.campo_hora_inicio.establecer('09:00')
        self.campo_hora_inicio.limpiar_error()
        self.campo_hora_fin.establecer('12:00')
        self.campo_hora_fin.limpiar_error()
        self.campo_inicio.establecer(date.today())
        self.campo_fin.establecer(date.today())
        self.campo_inicio.limpiar_error()
        self.campo_fin.limpiar_error()

    def _valores(self):
        return (self.campo_tema.obtener(), self.campo_lugar.obtener(), self._voluntarios.get(self.campo_responsable.obtener()), self.campo_inicio.obtener(), self.campo_fin.obtener(), self.campo_estado.obtener(), self._obtener_hora(self.campo_hora_inicio), self._obtener_hora(self.campo_hora_fin))

    def _obtener_hora(self, campo):
        texto = campo.obtener().strip()
        if not texto:
            return None
        try:
            return datetime.strptime(texto, '%H:%M').time()
        except ValueError:
            return 'INVALIDA'

    def guardar(self):
        self._limpiar_errores()
        valores = self._valores()
        if self._id_edicion is None:
            resultado = self.controlador.crear(valores[0], valores[1], valores[2], valores[3], valores[4], valores[5], valores[6], valores[7])
        else:
            resultado = self.controlador.actualizar(self._id_edicion, valores[0], valores[1], valores[2], valores[3], valores[4], valores[5], valores[6], valores[7])
        if not self._aceptar(resultado):
            return
        dialogos.informacion('Taller guardado', resultado.mensaje)
        self.cancelar_edicion()
        self.refrescar()
        if self._notebook is not None:
            self._notebook.select(self._tab_busqueda)

    def editar(self, id_taller):
        resultado = self.controlador.obtener(id_taller)
        if not resultado.exito:
            dialogos.error('No se pudo editar', resultado.mensaje)
            return
        taller = resultado.datos
        self._limpiar_errores()
        self._id_edicion = id_taller
        if self._notebook is not None:
            self._notebook.select(self._tab_registro)
        self.campo_tema.establecer(taller.tema)
        self.campo_lugar.establecer(taller.lugar)
        self.campo_inicio.establecer(taller.fecha_inicio)
        self.campo_fin.establecer(taller.fecha_finalizacion)
        self.campo_estado.establecer(taller.estado)
        self.campo_hora_inicio.establecer(self._formatear_hora(taller.hora_inicio) if taller.hora_inicio else '')
        self.campo_hora_fin.establecer(self._formatear_hora(taller.hora_finalizacion) if taller.hora_finalizacion else '')
        for etiqueta, id_usuario in self._voluntarios.items():
            if id_usuario == taller.id_usuario:
                self.campo_responsable.establecer(etiqueta)
        self.botones.modo_edicion(True)

    def cancelar_edicion(self):
        self._id_edicion = None
        self._restablecer_formulario()
        self.botones.modo_edicion(False)

    def archivar(self, id_taller):
        datos = self.controlador.datos_para_archivar(id_taller)
        if not datos.exito:
            dialogos.error('No se pudo archivar el taller', datos.mensaje)
            return
        if datos.datos['etapa'] == 'En curso':
            dialogos.error('No se puede archivar', 'El taller está en curso. No se permite eliminarlo ni archivarlo mientras se desarrolla.')
            return
        cantidad = datos.datos['inscripciones']
        aviso = '¿Archivar este taller? No se borrará el registro del taller.'
        if cantidad:
            aviso += f'\nSe conservarán sus {cantidad} inscripción(es) y todas las asistencias registradas.'
        aviso += '\nEl taller pasará a estado Inactivo y dejará de aparecer para nuevas inscripciones.'
        if not dialogos.confirmar_eliminacion(aviso):
            return
        resultado = self.controlador.archivar(id_taller)
        if not resultado.exito:
            dialogos.error('No se pudo archivar el taller', resultado.mensaje)
            return
        if self._id_edicion == id_taller:
            self.cancelar_edicion()
        self.refrescar()
