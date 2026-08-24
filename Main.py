# ==================================================
#               AGENDA AK — v1.5.0
#          App de Citas para Negocios
#         Javier Galvez • Iquique, Chile
# ==================================================

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.utils import platform
from kivy.core.window import Window
from datetime import datetime, timedelta
import json
import os
import webbrowser
from urllib.parse import quote

# 🎨 Configuración
if platform == 'android':
    from android.permissions import request_permissions, Permission
    request_permissions([Permission.INTERNET])
    Window.clearcolor = (0.95, 0.95, 0.97, 1)
else:
    Window.clearcolor = (0.95, 0.95, 0.97, 1)

# 🎨 COLORES — Estilo limpio
C = {
    'bg': (0.95, 0.95, 0.97, 1),
    'prim': (0.0, 0.47, 1.0, 1),
    'ok': (0.12, 0.7, 0.21, 1),
    'no': (0.83, 0.15, 0.15, 1),
    'txt': (0, 0, 0, 1),
    'claro': (0.4, 0.4, 0.42, 1)
}

# 🏷️ DATOS OFICIALES — AGENDA AK
APP_NOMBRE = "Agenda AK"
VERSION = "1.5.0"
DESARROLLADOR = "Javier Galvez"
PRECIO_APP = "$200.000 CLP"
MENSUAL = "$70.000 CLP"
PRUEBA_DIAS = 30
TELEFONO = "56931148845"
DIRECCION = "Av. Circunvalación, Sector Parapentes"
HORARIO = "Lunes a Viernes: 8:00 – 18:00"

# 💇 Servicios
SERVICIOS = ["Corte", "Manicure", "Pedicure", "Masajes", "Peinado", "Tinte", "Limpieza Facial", "Otros"]

# 📂 Archivos
if platform == 'android':
    from android.storage import app_storage_path
    CARPETA = app_storage_path()
else:
    CARPETA = os.path.dirname(os.path.abspath(__file__))

ARCHIVO_CITAS = os.path.join(CARPETA, 'agendaak_citas.json')
ARCHIVO_CFG = os.path.join(CARPETA, 'agendaak_config.json')

# ==================================================
#               APLICACIÓN PRINCIPAL
# ==================================================
class AgendaAK(App):
    title = APP_NOMBRE

    def build(self):
        self.citas = []
        self.fecha_hoy = datetime.now()
        self.cfg = self.cargar_cfg()
        self.activa = self.verificar_suscripcion()

        # Pestañas
        self.tabs = TabbedPanel()
        self.tabs.default_tab_text = "📅 Hoy"

        # ─── PESTAÑA 1: AGENDA DEL DÍA ───
        tab1 = TabbedPanelItem(text="📅 Hoy")
        box1 = BoxLayout(orientation='vertical', padding=12, spacing=8)

        # Navegación fecha
        nav = BoxLayout(size_hint_y=0.12, spacing=6)
        btn_ant = Button(text="◀", background_color=C['prim'], font_size=18)
        btn_ant.bind(on_press=lambda x: self.cambiar_dia(-1))
        self.lbl_fecha = Label(text=self.fecha_hoy.strftime("%d %b %Y"), font_size=20, bold=True, color=C['prim'])
        btn_sig = Button(text="▶", background_color=C['prim'], font_size=18)
        btn_sig.bind(on_press=lambda x: self.cambiar_dia(1))
        btn_hoy = Button(text="Hoy", background_color=C['ok'], font_size=14)
        btn_hoy.bind(on_press=lambda x: setattr(self, 'fecha_hoy', datetime.now()) or self.actualizar_lista())

        nav.add_widget(btn_ant)
        nav.add_widget(self.lbl_fecha)
        nav.add_widget(btn_sig)
        nav.add_widget(btn_hoy)
        box1.add_widget(nav)

        # Lista de citas
        scroll = ScrollView(size_hint_y=0.88)
        self.lista = BoxLayout(orientation='vertical', spacing=6, size_hint_y=None)
        self.lista.bind(minimum_height=self.lista.setter('height'))
        scroll.add_widget(self.lista)
        box1.add_widget(scroll)

        tab1.add_widget(box1)
        self.tabs.add_widget(tab1)

        # ─── PESTAÑA 2: NUEVA CITA ───
        tab2 = TabbedPanelItem(text="➕ Nueva")
        box2 = BoxLayout(orientation='vertical', padding=15, spacing=12)
        box2.add_widget(Label(text="📝 Agendar Cita", font_size=22, bold=True, color=C['prim'], size_hint_y=0.12))

        self.nombre = TextInput(hint_text="Nombre del cliente", font_size=17, padding=8)
        self.tel = TextInput(hint_text="Teléfono", font_size=17, padding=8, input_filter='int')
        self.fecha = TextInput(text=self.fecha_hoy.strftime("%d/%m/%Y"), font_size=17, padding=8)
        self.hora = TextInput(hint_text="Hora ej: 15:30", font_size=17, padding=8)
        self.servicio = Spinner(text="Selecciona Servicio", values=SERVICIOS, font_size=16)
        self.notas = TextInput(hint_text="Notas opcionales", font_size=15, padding=8)

        for c in [self.nombre, self.tel, self.fecha, self.hora, self.servicio, self.notas]:
            box2.add_widget(c)

        btn_guardar = Button(text="✅ GUARDAR", background_color=C['ok'], font_size=19, bold=True, size_hint_y=0.14)
        btn_guardar.bind(on_press=self.nueva_cita)
        box2.add_widget(btn_guardar)

        tab2.add_widget(box2)
        self.tabs.add_widget(tab2)

        # ─── PESTAÑA 3: AJUSTES ───
        tab3 = TabbedPanelItem(text="⚙️ Ajustes")
        box3 = BoxLayout(orientation='vertical', padding=15, spacing=12)
        box3.add_widget(Label(text=f"{APP_NOMBRE} v{VERSION}", font_size=22, bold=True, color=C['prim'], size_hint_y=0.1))
        box3.add_widget(Label(text=f"© 2026 {DESARROLLADOR}", font_size=13, color=C['claro'], size_hint_y=0.05))

        # Suscripción
        estado = "✅ ACTIVA" if self.activa else "⚠️ INACTIVA"
        vence = self.cfg.get('vencimiento', 'Sin activar')
        box3.add_widget(Label(text="🔔 SUSCRIPCIÓN", font_size=18, bold=True, size_hint_y=0.08))
        box3.add_widget(Label(text=f"Estado: {estado}", font_size=16, size_hint_y=0.06))
        box3.add_widget(Label(text=f"Vence: {vence}", font_size=15, size_hint_y=0.06))
        box3.add_widget(Label(text=f"App: {PRECIO_APP} • Mensual: {MENSUAL}", font_size=14, color=C['claro'], size_hint_y=0.06))

        btn_pago = Button(text="💳 ACTIVAR / PAGAR", background_color=C['ok'], font_size=16, size_hint_y=0.11)
        btn_pago.bind(on_press=self.pantalla_pago)
        btn_cod = Button(text="🔑 Ya pagué — Código", background_color=C['prim'], font_size=15, size_hint_y=0.1)
        btn_cod.bind(on_press=self.ingresar_codigo)

        box3.add_widget(btn_pago)
        box3.add_widget(btn_cod)

        # Datos negocio
        box3.add_widget(Label(text="🏪 TU NEGOCIO", font_size=18, bold=True, color=C['prim'], size_hint_y=0.08))
        self.negocio = TextInput(hint_text="Nombre de tu negocio", text=self.cfg.get('negocio',''), font_size=16, padding=8)
        self.ciudad = TextInput(hint_text="Ciudad", text=self.cfg.get('ciudad',''), font_size=16, padding=8)
        box3.add_widget(self.negocio)
        box3.add_widget(self.ciudad)

        btn_guardar_cfg = Button(text="💾 GUARDAR", background_color=C['prim'], font_size=15, size_hint_y=0.1)
        btn_guardar_cfg.bind(on_press=self.guardar_cfg)
        box3.add_widget(btn_guardar_cfg)

        tab3.add_widget(box3)
        self.tabs.add_widget(tab3)

        # Cargar datos
        self.cargar_citas()
        self.actualizar_lista()
        return self.tabs

    # ─── NAVEGACIÓN DE FECHA ───
    def cambiar_dia(self, delta):
        self.fecha_hoy += timedelta(days=delta)
        self.lbl_fecha.text = self.fecha_hoy.strftime("%d %b %Y")
        self.actualizar_lista()

    # ─── GUARDAR NUEVA CITA ───
    def nueva_cita(self, _):
        nom = self.nombre.text.strip()
        tel = self.tel.text.strip()
        fec = self.fecha.text.strip()
        hor = self.hora.text.strip()
        ser = self.servicio.text
        if not nom or not fec or not hor or ser == "Selecciona Servicio":
            self.msj("⚠️ Faltan datos", "Completa nombre, fecha, hora y servicio")
            return
        self.citas.append({
            "id": len(self.citas)+1, "nombre": nom, "tel": tel,
            "fecha": fec, "hora": hor, "servicio": ser,
            "notas": self.notas.text.strip()
        })
        self.guardar_citas()
        self.actualizar_lista()
        # Limpiar
        self.nombre.text = self.tel.text = self.hora.text = self.notas.text = ""
        self.servicio.text = "Selecciona Servicio"
        self.msj("✅ Cita guardada", f"{nom}\n{fec} a las {hor}")
        self.tabs.switch_to(self.tabs.tab_list[0])

    # ─── LISTA DEL DÍA ───
    def actualizar_lista(self):
        self.lista.clear_widgets()
        fec_str = self.fecha_hoy.strftime("%d/%m/%Y")
        dia = sorted([c for c in self.citas if c["fecha"] == fec_str], key=lambda x: x["hora"])
        if not dia:
            self.lista.add_widget(Label(text="🎉 Sin citas", font_size=20, color=C['claro'], size_hint_y=0.3))
            return
        for c in dia:
            tarjeta = BoxLayout(orientation='vertical', padding=12, spacing=4, size_hint_y=None, height=110)
            tarjeta.add_widget(Label(text=f"⏰ {c['hora']} — {c['nombre']}", font_size=17, bold=True, color=C['prim']))
            tarjeta.add_widget(Label(text=f"💇 {c['servicio']}", font_size=14))
            if c.get('tel'):
                tarjeta.add_widget(Label(text=f"📞 {c['tel']}", font_size=13, color=C['claro']))
            self.lista.add_widget(tarjeta)

    # ─── PANTALLA DE PAGO ───
    def pantalla_pago(self, _=None):
        cnt = BoxLayout(orientation='vertical', spacing=12, padding=18)
        cnt.add_widget(Label(text="💰 ACTIVAR AGENDA AK", font_size=22, bold=True, color=C['prim'], size_hint_y=0.12))
        cnt.add_widget(Label(text=f"App: {PRECIO_APP}", font_size=17, size_hint_y=0.07))
        cnt.add_widget(Label(text=f"Mensualidad: {MENSUAL}", font_size=17, size_hint_y=0.07))
        cnt.add_widget(Label(text="\n🏦 TRANSFERENCIA", font_size=16, bold=True, size_hint_y=0.07))
        cnt.add_widget(Label(text="Banco Falabella • Cuenta Corriente", font_size=14))
        cnt.add_widget(Label(text="N°: 1-983-294397-9", font_size=14, bold=True))
        cnt.add_widget(Label(text="RUT: 14.142540-4", font_size=14))
        cnt.add_widget(Label(text="Titular: Javier Galvez", font_size=14))
        cnt.add_widget(Label(text=f"\n📲 Envía comprobante por WhatsApp", font_size=13, color=C['claro'], size_hint_y=0.08))

        btn_env = Button(text="✅ ENVIAR COMPROBANTE", background_color=C['ok'], font_size=15, size_hint_y=0.12)
        btn_env.bind(on_press=lambda x: [pop.dismiss(), self.whatsapp()])
        btn_cerrar = Button(text="Cerrar", background_color=C['claro'], font_size=14, size_hint_y=0.1)

        bot = BoxLayout(spacing=10, size_hint_y=0.15)
        bot.add_widget(btn_cerrar)
        bot.add_widget(btn_env)
        cnt.add_widget(bot)

        pop = Popup(title="Activar Suscripción", content=cnt, size_hint=(0.92, 0.85), auto_dismiss=False)
        btn_cerrar.bind(on_press=pop.dismiss)
        pop.open()

    def whatsapp(self, _=None):
        msg = f"""🤖 COMPROBANTE — Agenda AK
──────────────────────
💰 Mensualidad: {MENSUAL}
🏪 Negocio: {self.cfg.get('negocio','Sin nombre')}
📍 {self.cfg.get('ciudad','')}
──────────────────────
✅ Pago realizado. Activar por favor."""
        webbrowser.open(f"https://wa.me/{TELEFONO}?text={quote(msg)}")
        self.msj("✅ WhatsApp abierto", "Envía el comprobante")

    # ─── INGRESAR CÓDIGO ───
    def ingresar_codigo(self, _=None):
        cnt = BoxLayout(orientation='vertical', spacing=18, padding=20)
        cnt.add_widget(Label(text="🔑 CÓDIGO DE ACTIVACIÓN", font_size=20, bold=True, color=C['prim'], size_hint_y=0.15))
        cnt.add_widget(Label(text="6 dígitos que te enviamos por WhatsApp", font_size=14, color=C['claro'], size_hint_y=0.12))
        cod = TextInput(hint_text="000000", font_size=28, padding=12, input_filter='int', max_length=6)
        cnt.add_widget(cod)

        btn_ok = Button(text="✅ ACTIVAR", background_color=C['ok'], font_size=18, bold=True, size_hint_y=0.15)
        btn_ok.bind(on_press=lambda x: self.activar(cod.text, pop))
        btn_no = Button(text="Cancelar", background_color=C['claro'], font_size=15, size_hint_y=0.12)

        bot = BoxLayout(spacing=10, size_hint_y=0.15)
        bot.add_widget(btn_no)
        bot.add_widget(btn_ok)
        cnt.add_widget(bot)

        pop = Popup(title="Ingresar Código", content=cnt, size_hint=(0.9, 0.55), auto_dismiss=False)
        btn_no.bind(on_press=pop.dismiss)
        pop.open()

    def activar(self, codigo, popup):
        if len(codigo) == 6 and codigo.isdigit():
            venc = (datetime.now() + timedelta(days=PRUEBA_DIAS)).strftime("%d/%m/%Y")
            self.cfg['activa'] = True
            self.cfg['vencimiento'] = venc
            self.guardar_cfg()
            self.activa = True
            popup.dismiss()
            self.msj("✅ ¡ACTIVADO!", f"Vence: {venc}\n¡Gracias por elegir Agenda AK! 💙")
            self.tabs.switch_to(self.tabs.tab_list[-1])
        else:
            self.msj("⚠️ Código inválido", "6 dígitos exactos")

    # ─── SISTEMA DE SUSCRIPCIÓN ───
    def verificar_suscripcion(self):
        if not self.cfg.get('activa'): return False
        try:
            ven = datetime.strptime(self.cfg.get('vencimiento',''), "%d/%m/%Y")
            return datetime.now() <= ven
        except:
            return False

    # ─── ARCHIVOS ───
    def cargar_citas(self):
        if os.path.exists(ARCHIVO_CITAS):
            try:
                with open(ARCHIVO_CITAS, 'r', encoding='utf-8') as f:
                    self.citas = json.load(f)
            except: self.citas = []
        else: self.citas = []

    def guardar_citas(self):
        with open(ARCHIVO_CITAS, 'w', encoding='utf-8') as f:
            json.dump(self.citas, f, ensure_ascii=False, indent=2)

    def cargar_cfg(self):
        self.cargar_citas()
        if os.path.exists(ARCHIVO_CFG):
            try:
                with open(ARCHIVO_CFG, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except: pass
        return {"vencimiento": "", "activa": False, "negocio": "", "ciudad": ""}

    def guardar_cfg(self, _=None):
        self.cfg['negocio'] = self.negocio.text.strip()
        self.cfg['ciudad'] = self.ciudad.text.strip()
        with open(ARCHIVO_CFG, 'w', encoding='utf-8') as f:
            json.dump(self.cfg, f, ensure_ascii=False, indent=2)
        self.msj("✅ Guardado", "Datos actualizados")

    def msj(self, tit, tex):
        Popup(title=tit, content=Label(text=tex, font_size=16), size_hint=(0.85, 0.4)).open()

if __name__ == "__main__":
    AgendaAK().run()
