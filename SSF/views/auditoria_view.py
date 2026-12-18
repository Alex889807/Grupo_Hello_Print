import tkinter as tk
from tkinter import filedialog
import ttkbootstrap as ttk
from config.configuracion import Colores
from views.componentes import Botones, Dialogos, VistaBase, botones, dialogos

class AuditoriaView(VistaBase):

    def __init__(self, master, controlador):
        super().__init__(master, controlador)
        encabezado = ttk.Frame(self)
        encabezado.pack(fill='x', pady=(0, 10))
        ttk.Label(encabezado, text='Últimos 500 movimientos registrados').pack(side='left')
        botones.exito(encabezado, 'Exportar CSV', self.exportar).pack(side='right', padx=(6, 0))
        botones.contorno(encabezado, 'Actualizar', self.refrescar).pack(side='right')
        columnas = ('id', 'usuario', 'correo', 'accion', 'resultado', 'fecha', 'hora')
        self.tabla = ttk.Treeview(self, columns=columnas, show='headings', height=20)
        titulos = ('ID', 'Usuario', 'Correo', 'Acción', 'Resultado', 'Fecha', 'Hora')
        anchos = (55, 130, 170, 280, 90, 95, 85)
        for columna, titulo, ancho in zip(columnas, titulos, anchos):
            self.tabla.heading(columna, text=titulo)
            self.tabla.column(columna, width=ancho, anchor='w')
        barra = ttk.Scrollbar(self, orient='vertical', command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra.set)
        self.tabla.pack(side='left', fill='both', expand=True)
        barra.pack(side='right', fill='y')
        self.refrescar()

    def refrescar(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        try:
            resultado = self.controlador.listar()
            if not resultado.exito:
                dialogos.error('Auditoría', resultado.mensaje)
                return
            for fila in resultado.datos:
                self.tabla.insert('', 'end', values=fila)
        except Exception as error:
            dialogos.error('Auditoría', str(error))

    def exportar(self):
        ruta = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv')], initialfile='auditoria_sgp_violencia.csv')
        if not ruta:
            return
        resultado = self.controlador.exportar_csv(ruta)
        if resultado.exito:
            dialogos.informacion('Exportación completada', resultado.mensaje)
        else:
            dialogos.error('No se pudo exportar', resultado.mensaje)
