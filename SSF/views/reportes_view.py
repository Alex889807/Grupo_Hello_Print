import tkinter as tk
from tkinter import filedialog
import ttkbootstrap as ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MultipleLocator
from config.configuracion import Tipografias, colores
from views.componentes import CampoCombo, TablaDatos, VistaBase, botones, dialogos, formatos


class Grafico(tk.Frame):

    def __init__(self, master, alto_pulgadas=4.4):
        super().__init__(master, bg=colores.FONDO)
        self._figura = Figure(figsize=(8.0, alto_pulgadas), dpi=100, facecolor=colores.FONDO)
        self._lienzo = FigureCanvasTkAgg(self._figura, master=self)
        self._widget_lienzo = self._lienzo.get_tk_widget()
        self._widget_lienzo.pack(fill='both', expand=True)
        self.bind('<Configure>', self._ajustar_tamano)
        self._ultimo_tamano = None

    def _ajustar_tamano(self, evento):
        ancho, alto = max(evento.width, 640), max(evento.height, 340)
        tamano = (ancho, alto)
        if tamano == self._ultimo_tamano:
            return
        self._ultimo_tamano = tamano
        self._figura.set_size_inches(ancho / self._figura.dpi, alto / self._figura.dpi, forward=False)
        self._lienzo.draw_idle()

    def mostrar_asistencia(self, etiquetas, porcentajes):
        self._figura.clear()
        eje = self._figura.add_subplot(111)
        eje.set_facecolor(colores.BLANCO)
        eje.set_title(
            'Evolución de la asistencia por sesión',
            color=colores.MORADO,
            fontsize=13,
            fontweight='bold',
            pad=14,
        )
        if not etiquetas:
            eje.text(
                0.5, 0.5,
                'Aún no hay sesiones de asistencia registradas',
                ha='center', va='center', color=colores.GRIS,
                fontsize=11, transform=eje.transAxes,
            )
            eje.set_xticks([])
            eje.set_yticks([])
            for lado in eje.spines.values():
                lado.set_visible(False)
        else:
            posiciones = list(range(1, len(etiquetas) + 1))
            valores = [0 if valor is None else valor for valor in porcentajes]
            eje.plot(
                posiciones, valores,
                marker='o', markersize=7, linewidth=2.4,
                color='#1683C7', label='Asistencia',
            )
            eje.set_xticks(posiciones)
            eje.set_xticklabels(etiquetas, fontsize=9)
            eje.set_xlabel('Número de sesión', labelpad=10)
            eje.set_ylabel('Porcentaje de asistencia', labelpad=10)
            eje.set_ylim(0, 100)
            eje.yaxis.set_major_locator(MultipleLocator(20))
            eje.grid(True, axis='y', alpha=0.25)
            eje.spines['top'].set_visible(False)
            eje.spines['right'].set_visible(False)
            eje.legend(frameon=False, loc='best')
        try:
            self._figura.tight_layout(pad=2.0)
        except (ValueError, RuntimeError):
            pass
        self._lienzo.draw_idle()


class ReportesView(VistaBase):

    def __init__(self, master, controlador):
        super().__init__(master, controlador, padding=18)
        self._talleres = {}
        self._sesiones = []
        self._construir_filtros()
        self._construir_apartados()
        self._cargar_talleres()

    def _construir_filtros(self):
        fila = ttk.Frame(self)
        fila.pack(fill='x', pady=(0, 8))
        self.campo_taller = CampoCombo(
            fila,
            'Taller',
            (),
            'Selecciona el taller cuya evolución de asistencia deseas consultar.',
            ancho=58,
        )
        self.campo_taller.pack(side='left', fill='x', expand=True, padx=(0, 10))
        botones.contorno(fila, 'Actualizar', self.refrescar).pack(
            side='right', padx=(6, 0), pady=(18, 0)
        )
        botones.exito(fila, 'Exportar CSV', self.exportar).pack(
            side='right', pady=(18, 0)
        )
        self.campo_taller.al_cambiar(self.refrescar)

    def _construir_apartados(self):
        self.apartados = ttk.Notebook(self)
        self.apartados.pack(fill='both', expand=True)

        self.pagina_asistencias = ttk.Frame(self.apartados, padding=8)
        self.pagina_grafica = ttk.Frame(self.apartados, padding=8)
        self.apartados.add(self.pagina_asistencias, text='Asistencias')
        self.apartados.add(self.pagina_grafica, text='Gráfica')

        tk.Label(
            self.pagina_asistencias,
            text='Tasa de asistencia por sesión: f(t) = A(t) / N × 100',
            bg=colores.FONDO,
            fg=colores.MORADO,
            font=Tipografias.NEGRITA,
            anchor='w',
        ).pack(fill='x', pady=(4, 8))

        self.tabla = TablaDatos(
            self.pagina_asistencias,
            [
                ('numero', 'Sesión'),
                ('fecha', 'Fecha'),
                ('inscritos', 'Inscritos (N)'),
                ('presentes', 'Presentes'),
                ('ausentes', 'Ausentes'),
                ('justificados', 'Justificados'),
                ('porcentaje', '% Asistencia'),
            ],
            [85, 115, 125, 105, 105, 125, 120],
            alto=10,
        )
        self.tabla.pack(fill='both', expand=True, pady=(0, 8))

        self.etiqueta_resumen = tk.Label(
            self.pagina_asistencias,
            text='',
            bg=colores.FONDO,
            fg=colores.MORADO,
            font=Tipografias.NEGRITA,
            anchor='w',
            justify='left',
            wraplength=1100,
        )
        self.etiqueta_resumen.pack(fill='x', pady=(4, 2))

        self.grafico = Grafico(self.pagina_grafica, alto_pulgadas=4.4)
        self.grafico.pack(fill='both', expand=True)

        self.apartados.select(self.pagina_asistencias)

    def _cargar_talleres(self):
        talleres = self._leer(self.controlador.talleres_para_reportes(), [])
        opciones = []
        for taller in talleres:
            opciones.append((
                f'{taller.tema} ({formatos.fecha(taller.fecha_inicio)})',
                taller.id_taller,
            ))
        self._talleres = formatos.mapa_unico(opciones)
        self.campo_taller.actualizar_valores(list(self._talleres))
        if self._talleres:
            self.campo_taller.establecer(next(iter(self._talleres)))
            self.refrescar()
        else:
            self._mostrar_sin_talleres()

    def _mostrar_sin_talleres(self):
        self.tabla.cargar([])
        self.grafico.mostrar_asistencia([], [])
        self.etiqueta_resumen.configure(text='No hay talleres registrados.')

    def refrescar(self):
        id_taller = self._talleres.get(self.campo_taller.obtener())
        if id_taller is None:
            self.tabla.cargar([])
            self.grafico.mostrar_asistencia([], [])
            self.etiqueta_resumen.configure(
                text='Selecciona un taller para consultar sus sesiones.'
            )
            return

        resultado = self.controlador.resumen_sesiones(id_taller)
        if not resultado.exito:
            self._mostrar_fallo(resultado)
            return

        datos = resultado.datos
        self._sesiones = datos['sesiones']
        filas = []
        etiquetas = []
        porcentajes = []
        for sesion in self._sesiones:
            etiqueta = f'Sesión {sesion.numero}'
            etiquetas.append(etiqueta)
            porcentajes.append(sesion.porcentaje_asistencia)
            filas.append((
                sesion.numero,
                etiqueta,
                formatos.fecha(sesion.fecha),
                sesion.inscritos,
                sesion.presentes,
                sesion.ausentes,
                sesion.justificados,
                self.controlador.formatear_porcentaje(sesion.porcentaje_asistencia),
            ))

        self.tabla.cargar(filas)
        self.grafico.mostrar_asistencia(etiquetas, porcentajes)
        if self._sesiones:
            ultima = self._sesiones[-1]
            porcentaje = self.controlador.formatear_porcentaje(
                ultima.porcentaje_asistencia
            )
            resumen = (
                f"{datos['taller'].tema} · {datos['inscritos']} inscritos · "
                f"{len(self._sesiones)} sesión(es) registradas · "
                f'Última sesión: {porcentaje}'
            )
        else:
            resumen = (
                f"{datos['taller'].tema} · {datos['inscritos']} inscritos · "
                'Aún no hay asistencias registradas por sesión.'
            )
        self.etiqueta_resumen.configure(text=resumen)

    def exportar(self):
        id_taller = self._talleres.get(self.campo_taller.obtener())
        if id_taller is None:
            dialogos.advertencia(
                'Selecciona un taller',
                'Elige un taller antes de exportar el reporte.',
            )
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension='.csv',
            filetypes=[('CSV', '*.csv')],
            initialfile='reporte_asistencia_por_sesion.csv',
        )
        if not ruta:
            return
        resultado = self.controlador.exportar_sesiones_csv(ruta, id_taller)
        if resultado.exito:
            dialogos.informacion('Exportado', resultado.mensaje)
        else:
            dialogos.error('No se pudo exportar', resultado.mensaje)
