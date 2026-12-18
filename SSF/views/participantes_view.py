import tkinter as tk
from datetime import date
import ttkbootstrap as ttk
from config.configuracion import Tipografias, colores, reglas_negocio
from controllers.participante_controller import ParticipanteController
from views.componentes import BarraBusqueda, BotonesEdicion, CampoCombo, CampoFecha, CampoTexto, TablaDatos, VistaBase, dialogos, formularios


class ParticipantesView(VistaBase):

    def __init__(self, master, controlador):
        super().__init__(master, controlador)
        self._id_edicion = None
        self._codigo_edicion = ''
        self._id_taller_filtro = None
        self._nombre_taller_filtro = 'Todos los talleres'

        if self.controlador.es_coordinador:
            self._notebook = ttk.Notebook(self)
            self._notebook.pack(fill='both', expand=True, padx=8, pady=8)
            self._tab_registro = ttk.Frame(self._notebook, padding=10)
            self._tab_busqueda = ttk.Frame(self._notebook, padding=10)
            self._notebook.add(self._tab_registro, text='Registrar participante')
            self._notebook.add(self._tab_busqueda, text='Buscar participantes')
            self._construir_formulario(self._tab_registro)
            self._construir_tabla(self._tab_busqueda)
            self._notebook.select(self._tab_busqueda)
        elif self.controlador.es_administrador:
            self._notebook = None
            aviso = ttk.Label(
                self,
                text='Consulta administrativa: puedes revisar los datos completos y eliminar participantes. El registro y la edición corresponden al Coordinador.',
                bootstyle='info', wraplength=980
            )
            aviso.pack(fill='x', pady=(0, 12))
        else:
            self._notebook = None
            aviso = ttk.Label(
                self,
                text='Consulta de participantes de tus talleres asignados. Solo se muestran código único, nombre y taller; no puedes consultar datos personales ni editar o eliminar registros.',
                bootstyle='info', wraplength=980
            )
            aviso.pack(fill='x', pady=(0, 12))

        if not self.controlador.es_coordinador:
            self._construir_tabla(self)
        self.refrescar()

    def _construir_formulario(self, parent):
        marco = ttk.Labelframe(parent, text='Datos del participante', padding=14)
        marco.pack(fill='x')
        hoy = date.today()
        self.campo_nombre = self._registrar('nombre', CampoTexto(marco, 'Nombre completo', 'Nombres y apellidos de la persona. Solo letras: no se aceptan números ni símbolos.', solo_nombre=True, max_longitud=150))
        self.campo_ci = self._registrar('ci', CampoTexto(marco, 'CI', 'Cédula de identidad obligatoria. Escribe únicamente números, entre 5 y 10 dígitos.', solo_digitos=10, max_longitud=10))
        self.campo_nacimiento = self._registrar('fecha_nacimiento', CampoFecha(marco, 'Fecha de nacimiento', f'Se elige en el calendario. Pueden participar personas de {reglas_negocio.EDAD_MINIMA} a {reglas_negocio.EDAD_MAXIMA} años.', maxima=hoy, inicio_calendario=date(hoy.year - 18, 1, 1)))
        self.campo_genero = self._registrar('genero', CampoCombo(marco, 'Género', reglas_negocio.GENEROS, 'Elige cómo se identifica la persona.'))
        self.campo_titular = self._registrar('titular', CampoCombo(marco, 'El teléfono pertenece a', reglas_negocio.TITULARES_TELEFONO, 'Indica si el número de contacto es del participante, de su madre, padre o tutor.'))
        telefono = tk.Frame(marco, bg=colores.FONDO)
        self.campo_prefijo = self._registrar('prefijo', CampoCombo(telefono, 'Prefijo', reglas_negocio.PREFIJOS_TELEFONICOS, 'Código internacional del país. Bolivia: +591.', ancho=7))
        self.campo_telefono = self._registrar('telefono', CampoTexto(telefono, 'Teléfono de contacto', 'Solo el número, sin el prefijo y sin espacios.', solo_digitos=12, ancho=16))
        self.campo_prefijo.grid(row=0, column=0, sticky='new', padx=(0, 8))
        self.campo_telefono.grid(row=0, column=1, sticky='new')
        telefono.columnconfigure(1, weight=1)
        formularios.distribuir(marco, [self.campo_nombre, self.campo_ci, self.campo_nacimiento, self.campo_genero, telefono, self.campo_titular], columnas=3)
        self.etiqueta_info = tk.Label(marco, text='', bg=colores.FONDO, fg=colores.TURQUESA, font=Tipografias.NEGRITA, anchor='w')
        self.etiqueta_info.grid(row=2, column=0, columnspan=3, sticky='w', padx=10, pady=(4, 0))
        self.campo_nacimiento.al_cambiar(self._actualizar_info)
        self.botones = BotonesEdicion(marco, 'Registrar', self.guardar, self.cancelar_edicion)
        self.botones.grid(row=3, column=0, columnspan=3, pady=(10, 0))
        self._restablecer_formulario()

    def _construir_tabla(self, parent):
        cabecera = ttk.Frame(parent)
        cabecera.pack(fill='x', pady=(16, 6))
        self.busqueda = BarraBusqueda(cabecera, self._al_buscar)
        self.busqueda.pack(side='left')

        self._filtro_taller_var = tk.StringVar(master=cabecera, value='TODOS')
        self._menu_talleres = tk.Menu(
            cabecera, tearoff=0, bg=colores.BLANCO, fg=colores.TEXTO,
            activebackground=colores.MORADO, activeforeground=colores.BLANCO,
            postcommand=self._actualizar_menu_talleres
        )
        self._boton_talleres = ttk.Menubutton(
            cabecera, text='Talleres ▾', menu=self._menu_talleres,
            bootstyle='outline-primary'
        )
        self._boton_talleres.pack(side='left', padx=(6, 8))
        self.etiqueta_filtro = ttk.Label(cabecera, text='Todos los talleres', bootstyle='secondary')
        self.etiqueta_filtro.pack(side='left')

        if self.controlador.es_administrador:
            columnas = [
                ('codigo', 'Código'), ('ci', 'CI'), ('nombre', 'Nombre completo'),
                ('nacimiento', 'Fecha de nacimiento'), ('edad', 'Edad'),
                ('categoria', 'Categoría'), ('genero', 'Género'),
                ('telefono', 'Teléfono'), ('titular', 'Titular del teléfono')
            ]
            anchos = [120, 115, 220, 145, 65, 130, 105, 145, 150]
            self.tabla = TablaDatos(parent, columnas, anchos, al_eliminar=self.eliminar)
        elif self.controlador.es_coordinador:
            columnas = [('codigo', 'Código'), ('nombre', 'Nombre completo'), ('edad', 'Edad'), ('categoria', 'Categoría'), ('genero', 'Género')]
            anchos = [120, 300, 70, 150, 120]
            self.tabla = TablaDatos(parent, columnas, anchos, al_editar=self.editar, al_eliminar=self.eliminar)
        else:
            columnas = [('codigo', 'Código único'), ('nombre', 'Nombre'), ('talleres', 'Taller(es) asignado(s)')]
            anchos = [130, 220, 520]
            self.tabla = TablaDatos(parent, columnas, anchos)
        self.tabla.pack(fill='both', expand=True)

    def _actualizar_menu_talleres(self):
        self._menu_talleres.delete(0, 'end')
        self._menu_talleres.add_radiobutton(
            label='Todos los talleres', variable=self._filtro_taller_var,
            value='TODOS', command=self._al_cambiar_filtro_taller
        )
        self._menu_talleres.add_separator()
        talleres = self._leer(self.controlador.listar_talleres_filtro(), [])
        ids_disponibles = []
        for taller in talleres:
            etiqueta = taller.tema
            if taller.fecha_inicio:
                etiqueta += ' (' + taller.fecha_inicio.strftime('%d/%m/%Y') + ')'
            if taller.estado != 'Activo':
                etiqueta += ' · Inactivo'
            ids_disponibles.append(str(taller.id_taller))
            self._menu_talleres.add_radiobutton(
                label=etiqueta,
                variable=self._filtro_taller_var,
                value=str(taller.id_taller),
                command=self._al_cambiar_filtro_taller
            )
        if self._filtro_taller_var.get() != 'TODOS' and self._filtro_taller_var.get() not in ids_disponibles:
            self._filtro_taller_var.set('TODOS')
            self._id_taller_filtro = None
            self._nombre_taller_filtro = 'Todos los talleres'
            self.etiqueta_filtro.configure(text=self._nombre_taller_filtro)

    def _al_cambiar_filtro_taller(self):
        valor = self._filtro_taller_var.get()
        self._id_taller_filtro = None if valor == 'TODOS' else int(valor)
        if self._id_taller_filtro is None:
            self._nombre_taller_filtro = 'Todos los talleres'
        else:
            talleres = self._leer(self.controlador.listar_talleres_filtro(), [])
            for taller in talleres:
                if taller.id_taller == self._id_taller_filtro:
                    self._nombre_taller_filtro = taller.tema
                    break
        self.etiqueta_filtro.configure(text=self._nombre_taller_filtro)
        self.refrescar()

    def _al_buscar(self, texto):
        self.refrescar()

    def _fecha_tabla(self, valor):
        if valor is None:
            return ''
        if hasattr(valor, 'strftime'):
            return valor.strftime('%d/%m/%Y')
        return str(valor)

    def refrescar(self):
        participantes = self._leer(
            self.controlador.listar(self.busqueda.texto(), id_taller=self._id_taller_filtro), []
        )
        filas = []
        for participante in participantes:
            if self.controlador.es_administrador:
                filas.append((
                    participante.id_participante, participante.codigo_unico,
                    participante.ci, participante.nombre_completo,
                    self._fecha_tabla(participante.fecha_nacimiento), participante.edad,
                    participante.categoria_edad, participante.genero,
                    participante.telefono_completo, participante.titular_telefono
                ))
            elif self.controlador.es_coordinador:
                filas.append((
                    participante.id_participante, participante.codigo_unico,
                    participante.nombre_completo, participante.edad,
                    participante.categoria_edad, participante.genero
                ))
            else:
                filas.append((
                    participante.id_participante, participante.codigo_unico,
                    participante.nombre_completo, participante.talleres
                ))
        self.tabla.cargar(filas)

    def _actualizar_info(self):
        partes = []
        if self._codigo_edicion:
            partes.append(f'Código único: {self._codigo_edicion}')
        edad = self.controlador.describir_edad(self.campo_nacimiento.obtener())
        if edad:
            partes.append(f'Edad: {edad}')
        self.etiqueta_info.configure(text='   ·   '.join(partes))

    def _restablecer_formulario(self):
        for campo in (self.campo_nombre, self.campo_ci, self.campo_nacimiento, self.campo_genero, self.campo_telefono, self.campo_titular):
            campo.limpiar()
        self.campo_prefijo.establecer(reglas_negocio.PREFIJO_POR_DEFECTO)
        self.campo_prefijo.limpiar_error()
        self._codigo_edicion = ''
        self._actualizar_info()

    def _valores(self):
        return (self.campo_ci.obtener(), self.campo_nombre.obtener(), self.campo_nacimiento.obtener(), self.campo_genero.obtener(), self.campo_prefijo.obtener(), self.campo_telefono.obtener(), self.campo_titular.obtener())

    def guardar(self):
        self._limpiar_errores()
        valores = self._valores()
        if self._id_edicion is None:
            resultado = self.controlador.registrar(valores[0], valores[1], valores[2], valores[3], valores[4], valores[5], valores[6])
        else:
            resultado = self.controlador.actualizar(self._id_edicion, valores[0], valores[1], valores[2], valores[3], valores[4], valores[5], valores[6])
        if not self._aceptar(resultado):
            return
        dialogos.informacion('Participante guardado', resultado.mensaje)
        self.cancelar_edicion()
        self.refrescar()
        if self._notebook is not None:
            self._notebook.select(self._tab_busqueda)

    def editar(self, id_participante):
        resultado = self.controlador.obtener(id_participante)
        if not resultado.exito:
            dialogos.error('No se pudo editar', resultado.mensaje)
            return
        p = resultado.datos
        self._limpiar_errores()
        self._id_edicion = id_participante
        if self._notebook is not None:
            self._notebook.select(self._tab_registro)
        self.campo_nombre.establecer(p.nombre_completo)
        self.campo_ci.establecer(p.ci)
        self.campo_nacimiento.establecer(p.fecha_nacimiento)
        self.campo_genero.establecer(p.genero)
        self.campo_prefijo.establecer(p.prefijo_telefono)
        self.campo_telefono.establecer(p.telefono_contacto)
        self.campo_titular.establecer(p.titular_telefono)
        self._codigo_edicion = p.codigo_unico
        self._actualizar_info()
        self.botones.modo_edicion(True)

    def cancelar_edicion(self):
        self._id_edicion = None
        self._restablecer_formulario()
        self.botones.modo_edicion(False)

    def eliminar(self, id_participante):
        cantidad = self.controlador.datos_para_eliminar(id_participante)
        if not cantidad.exito:
            dialogos.error('No se pudo eliminar', cantidad.mensaje)
            return
        aviso = '¿Eliminar permanentemente este participante?'
        if cantidad.datos:
            aviso += f'\nEstá inscrito en {cantidad.datos} taller(es): también se borrarán todas sus inscripciones y asistencias asociadas. Esta acción no se puede deshacer.'
        if not dialogos.confirmar_eliminacion(aviso):
            return
        resultado = self.controlador.eliminar(id_participante)
        if not resultado.exito:
            dialogos.error('No se pudo eliminar', resultado.mensaje)
            return
        if self._id_edicion == id_participante:
            self.cancelar_edicion()
        self.refrescar()
