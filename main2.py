import json
import random
import os
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window

# Sötét / Zöld sportos téma beállítása
Window.clearcolor = (0.1, 0.12, 0.15, 1)  # Sötétszürke háttér

bajnoksag_adatok = {
    "csapatok": [],
    "sima_meccsek": [],
    "csoportok": {},
    "tabellak": {},
    "csoport_meccsek": [],
    "kieses_fordulo": [],
    "kieses_nev": "Rájátszás"
}

def mentes_fajlba(fajlnev="bajnoksag_mentes"):
    if not fajlnev.endswith(".json"):
        fajlnev += ".json"
        
    mentheto_data = {
        "csapatok": bajnoksag_adatok["csapatok"],
        "csoportok": bajnoksag_adatok["csoportok"],
        "tabellak": bajnoksag_adatok["tabellak"],
        "sima_meccsek_data": [
            (h, g1.text if hasattr(g1, 'text') else g1, g2.text if hasattr(g2, 'text') else g2, v)
            for h, g1, g2, v in bajnoksag_adatok["sima_meccsek"]
        ],
        "csoport_meccsek_data": [
            (cs, h, g1.text if hasattr(g1, 'text') else g1, g2.text if hasattr(g2, 'text') else g2, v)
            for cs, h, g1, g2, v in bajnoksag_adatok["csoport_meccsek"]
        ],
        "kieses_fordulo_data": [
            (h, g1.text if hasattr(g1, 'text') else g1, g2.text if hasattr(g2, 'text') else g2, v)
            for h, g1, g2, v in bajnoksag_adatok["kieses_fordulo"]
        ],
        "kieses_nev": bajnoksag_adatok["kieses_nev"]
    }
    with open(fajlnev, "w", encoding="utf-8") as f:
        json.dump(mentheto_data, f, ensure_ascii=False, indent=4)
    return fajlnev

def betoltes_fajlbol(fajlnev="bajnoksag_mentes"):
    global bajnoksag_adatok
    if not fajlnev.endswith(".json"):
        fajlnev += ".json"
        
    if not os.path.exists(fajlnev):
        return False, fajlnev

    with open(fajlnev, "r", encoding="utf-8") as f:
        data = json.load(f)
        bajnoksag_adatok["csapatok"] = data.get("csapatok", [])
        bajnoksag_adatok["csoportok"] = data.get("csoportok", {})
        bajnoksag_adatok["tabellak"] = data.get("tabellak", {})
        bajnoksag_adatok["kieses_nev"] = data.get("kieses_nev", "Rájátszás")
        
        bajnoksag_adatok["sima_meccsek"] = [(h, g1, g2, v) for h, g1, g2, v in data.get("sima_meccsek_data", [])]
        bajnoksag_adatok["csoport_meccsek"] = [(cs, h, g1, g2, v) for cs, h, g1, g2, v in data.get("csoport_meccsek_data", [])]
        bajnoksag_adatok["kieses_fordulo"] = [(h, g1, g2, v) for h, g1, g2, v in data.get("kieses_fordulo_data", [])]
        return True, fajlnev

def zold_gomb(text, on_press, height=45, size_hint_x=1):
    btn = Button(
        text=text,
        size_hint_y=None,
        height=height,
        size_hint_x=size_hint_x,
        background_normal='',
        background_color=(0.18, 0.65, 0.41, 1),
        color=(1, 1, 1, 1),
        bold=True
    )
    btn.bind(on_press=on_press)
    return btn

def szurke_gomb(text, on_press, height=45):
    btn = Button(
        text=text,
        size_hint_y=None,
        height=height,
        background_normal='',
        background_color=(0.3, 0.35, 0.4, 1),
        color=(1, 1, 1, 1)
    )
    btn.bind(on_press=on_press)
    return btn

class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=15, spacing=10)
        
        layout.add_widget(Label(text="⚽ BAJNOKSÁG KEZELŐ ⚽", font_size='24sp', bold=True, color=(0.2, 0.8, 0.4, 1), size_hint_y=None, height=40))

        # Csapat hozzáadása
        inp_lay = BoxLayout(orientation='horizontal', size_hint_y=None, height=40, spacing=5)
        self.cs_in = TextInput(hint_text="Új csapat neve...", multiline=False, background_color=(0.2, 0.25, 0.3, 1), foreground_color=(1, 1, 1, 1))
        self.cs_in.bind(on_text_validate=self.hozzaad)
        btn_add = zold_gomb("➕ Hozzáadás", self.hozzaad, height=40, size_hint_x=0.35)
        inp_lay.add_widget(self.cs_in)
        inp_lay.add_widget(btn_add)
        layout.add_widget(inp_lay)

        self.lbl_csapatok = Label(text="Még nincs megadva csapat.", color=(0.8, 0.8, 0.8, 1), size_hint_y=None, height=40)
        layout.add_widget(self.lbl_csapatok)

        # Módválasztók
        layout.add_widget(zold_gomb("1. Sima Tabellás Bajnokság", self.start_sima))
        layout.add_widget(zold_gomb("2. Csoportkör + Rájátszás (8/16/32)", self.start_csoport))

        # Mentés / Betöltés testreszabott fájlnévvel
        file_lay = BoxLayout(orientation='horizontal', size_hint_y=None, height=40, spacing=5)
        self.file_in = TextInput(text="bajnoksag_mentes", hint_text="Fájl neve...", multiline=False, background_color=(0.2, 0.25, 0.3, 1), foreground_color=(1, 1, 1, 1))
        file_lay.add_widget(Label(text="Fájl neve:", size_hint_x=0.3, color=(0.7,0.7,0.7,1)))
        file_lay.add_widget(self.file_in)
        layout.add_widget(file_lay)

        btn_save = szurke_gomb("💾 Mentés Ezen a Néven", self.mentes)
        btn_load = szurke_gomb("📂 Betöltés Ezen a Néven", self.betoltes)
        layout.add_widget(btn_save)
        layout.add_widget(btn_load)

        self.info_lbl = Label(text="", size_hint_y=None, height=30, color=(1, 0.4, 0.4, 1))
        layout.add_widget(self.info_lbl)

        self.add_widget(layout)

    def hozzaad(self, instance):
        nev = self.cs_in.text.strip()
        if nev and nev not in bajnoksag_adatok["csapatok"]:
            bajnoksag_adatok["csapatok"].append(nev)
            self.cs_in.text = ""
            self.lbl_csapatok.text = f"Csapatok ({len(bajnoksag_adatok['csapatok'])}): " + ", ".join(bajnoksag_adatok["csapatok"])

    def start_sima(self, instance):
        if len(bajnoksag_adatok["csapatok"]) < 2:
            self.info_lbl.text = "Hiba: Legalább 2 csapat kell!"
            return
        self.info_lbl.text = ""
        self.manager.get_screen('sima_screen').betolt_sima_meccsek()
        self.manager.current = 'sima_screen'

    def start_csoport(self, instance):
        n = len(bajnoksag_adatok["csapatok"])
        if n not in [8, 16, 32]:
            self.info_lbl.text = f"Hiba: Pontosan 8, 16 vagy 32 csapat kell! (Jelenleg: {n})"
            return
        self.info_lbl.text = ""
        
        cs_lista = bajnoksag_adatok["csapatok"].copy()
        random.shuffle(cs_lista)
        
        bajnoksag_adatok["csoportok"] = {}
        bajnoksag_adatok["tabellak"] = {}
        
        csoport_db = n // 4
        for i in range(csoport_db):
            cs_nev = chr(65 + i)
            csapatok_cs = cs_lista[i*4 : (i+1)*4]
            bajnoksag_adatok["csoportok"][cs_nev] = csapatok_cs
            bajnoksag_adatok["tabellak"][cs_nev] = {c: {"p": 0, "lott": 0, "kapott": 0} for c in csapatok_cs}

        self.manager.get_screen('csoport_screen').betolt_csoportok()
        self.manager.current = 'csoport_screen'

    def mentes(self, instance):
        fname = self.file_in.text.strip() or "bajnoksag_mentes"
        saved_name = mentes_fajlba(fname)
        self.info_lbl.color = (0.2, 0.9, 0.4, 1)
        self.info_lbl.text = f"Sikeresen elmentve: {saved_name}"

    def betoltes(self, instance):
        fname = self.file_in.text.strip() or "bajnoksag_mentes"
        success, loaded_name = betoltes_fajlbol(fname)
        if success:
            self.lbl_csapatok.text = f"Csapatok ({len(bajnoksag_adatok['csapatok'])}): " + ", ".join(bajnoksag_adatok["csapatok"])
            self.info_lbl.color = (0.2, 0.9, 0.4, 1)
            self.info_lbl.text = f"Sikeresen betöltve: {loaded_name}"
        else:
            self.info_lbl.color = (1, 0.4, 0.4, 1)
            self.info_lbl.text = f"Hiba: Nem található ilyen fájl ({loaded_name})!"

class SimaTabellaScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        self.add_widget(self.layout)

    def betolt_sima_meccsek(self):
        self.layout.clear_widgets()
        is_loaded = len(bajnoksag_adatok["sima_meccsek"]) > 0 and not isinstance(bajnoksag_adatok["sima_meccsek"][0][1], TextInput)

        self.layout.add_widget(Label(text="=== SIMA TABELLÁS BAJNOKSÁG ===", font_size='20sp', bold=True, color=(0.2, 0.8, 0.4, 1), size_hint_y=None, height=35))

        scroll = ScrollView()
        content = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5)
        content.bind(minimum_height=content.setter('height'))

        csapatok = bajnoksag_adatok["csapatok"]
        meccsek_temp = []

        if is_loaded:
            for h, g1_val, g2_val, v in bajnoksag_adatok["sima_meccsek"]:
                row = BoxLayout(orientation='horizontal', size_hint_y=None, height=35, spacing=5)
                h_label = Label(text=h, size_hint_x=0.35, halign='right')
                g1_in = TextInput(text=str(g1_val), multiline=False, input_filter='int', size_hint_x=0.15, background_color=(0.2,0.25,0.3,1), foreground_color=(1,1,1,1))
                vs = Label(text="-", size_hint_x=0.05)
                g2_in = TextInput(text=str(g2_val), multiline=False, input_filter='int', size_hint_x=0.15, background_color=(0.2,0.25,0.3,1), foreground_color=(1,1,1,1))
                v_label = Label(text=v, size_hint_x=0.35, halign='left')

                row.add_widget(h_label)
                row.add_widget(g1_in)
                row.add_widget(vs)
                row.add_widget(g2_in)
                row.add_widget(v_label)
                content.add_widget(row)
                meccsek_temp.append((h, g1_in, g2_in, v))
        else:
            n = len(csapatok)
            for i in range(n):
                for j in range(i + 1, n):
                    row = BoxLayout(orientation='horizontal', size_hint_y=None, height=35, spacing=5)
                    h_label = Label(text=csapatok[i], size_hint_x=0.35, halign='right')
                    g1_in = TextInput(text="0", multiline=False, input_filter='int', size_hint_x=0.15, background_color=(0.2,0.25,0.3,1), foreground_color=(1,1,1,1))
                    vs = Label(text="-", size_hint_x=0.05)
                    g2_in = TextInput(text="0", multiline=False, input_filter='int', size_hint_x=0.15, background_color=(0.2,0.25,0.3,1), foreground_color=(1,1,1,1))
                    v_label = Label(text=csapatok[j], size_hint_x=0.35, halign='left')

                    row.add_widget(h_label)
                    row.add_widget(g1_in)
                    row.add_widget(vs)
                    row.add_widget(g2_in)
                    row.add_widget(v_label)

                    content.add_widget(row)
                    meccsek_temp.append((csapatok[i], g1_in, g2_in, csapatok[j]))

        bajnoksag_adatok["sima_meccsek"] = meccsek_temp
        scroll.add_widget(content)
        self.layout.add_widget(scroll)

        self.tabella_label = Label(text="", size_hint_y=None, height=180, font_size='13sp', color=(0.9, 0.9, 0.9, 1))
        self.layout.add_widget(self.tabella_label)

        btn_lay = BoxLayout(orientation='horizontal', size_hint_y=None, height=45, spacing=10)
        btn_calc = zold_gomb("Tabella Frissítése", self.szamol_tabella)
        btn_back = szurke_gomb("Vissza a Főmenübe", self.go_back)
        btn_lay.add_widget(btn_calc)
        btn_lay.add_widget(btn_back)
        self.layout.add_widget(btn_lay)

    def szamol_tabella(self, instance):
        adatok = {cs: {"p": 0, "lott": 0, "kapott": 0} for cs in bajnoksag_adatok["csapatok"]}

        for hazai, g1_in, g2_in, vendeg in bajnoksag_adatok["sima_meccsek"]:
            gh = int(g1_in.text) if g1_in.text.isdigit() else 0
            gv = int(g2_in.text) if g2_in.text.isdigit() else 0

            adatok[hazai]["lott"] += gh
            adatok[hazai]["kapott"] += gv
            adatok[vendeg]["lott"] += gv
            adatok[vendeg]["kapott"] += gh

            if gh > gv:
                adatok[hazai]["p"] += 3
            elif gv > gh:
                adatok[vendeg]["p"] += 3
            else:
                adatok[hazai]["p"] += 1
                adatok[vendeg]["p"] += 1

        tabella = sorted(adatok.items(), key=lambda x: (x[1]["p"], x[1]["lott"] - x[1]["kapott"]), reverse=True)

        res_text = "=== JELENLEGI TABELLA ===\n"
        res_text += f"{'Hely':<5} {'Csapat':<12} {'P':<4} {'Gólok':<8}\n"
        res_text += "-" * 30 + "\n"
        for idx, (cs, st) in enumerate(tabella, 1):
            res_text += f"{idx:<5} {cs:<12} {st['p']:<4} {st['lott']}:{st['kapott']:<8}\n"

        self.tabella_label.text = res_text

    def go_back(self, instance):
        self.manager.current = 'main_screen'

class CsoportScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        self.add_widget(self.layout)

    def betolt_csoportok(self):
        self.layout.clear_widgets()
        bajnoksag_adatok["csoport_meccsek"] = []

        self.layout.add_widget(Label(text="=== CSOPORTKÖR ===", font_size='20sp', bold=True, color=(0.2, 0.8, 0.4, 1), size_hint_y=None, height=35))

        scroll = ScrollView()
        content = BoxLayout(orientation='vertical', size_hint_y=None, spacing=15)
        content.bind(minimum_height=content.setter('height'))

        for cs_nev, csapatok in bajnoksag_adatok["csoportok"].items():
            content.add_widget(Label(text=f"--- {cs_nev} CSOPORT ---", font_size='16sp', size_hint_y=None, height=30, bold=True, color=(1, 0.8, 0.2, 1)))
            
            for i in range(len(csapatok)):
                for j in range(i+1, len(csapatok)):
                    row = BoxLayout(orientation='horizontal', size_hint_y=None, height=35, spacing=5)
                    h_label = Label(text=csapatok[i], size_hint_x=0.35, halign='right')
                    g1_in = TextInput(text="0", multiline=False, input_filter='int', size_hint_x=0.15, background_color=(0.2,0.25,0.3,1), foreground_color=(1,1,1,1))
                    vs = Label(text="-", size_hint_x=0.05)
                    g2_in = TextInput(text="0", multiline=False, input_filter='int', size_hint_x=0.15, background_color=(0.2,0.25,0.3,1), foreground_color=(1,1,1,1))
                    v_label = Label(text=csapatok[j], size_hint_x=0.35, halign='left')

                    row.add_widget(h_label)
                    row.add_widget(g1_in)
                    row.add_widget(vs)
                    row.add_widget(g2_in)
                    row.add_widget(v_label)

                    content.add_widget(row)
                    bajnoksag_adatok["csoport_meccsek"].append((cs_nev, csapatok[i], g1_in, g2_in, csapatok[j]))

        scroll.add_widget(content)
        self.layout.add_widget(scroll)

        btn_lay = BoxLayout(orientation='horizontal', size_hint_y=None, height=45, spacing=10)
        btn_calc = zold_gomb("Tovább a Rájátszásra", self.tovabb_kiesesre)
        btn_lay.add_widget(btn_calc)
        self.layout.add_widget(btn_lay)

    def tovabb_kiesesre(self, instance):
        for cs_nev in bajnoksag_adatok["tabellak"]:
            for c in bajnoksag_adatok["tabellak"][cs_nev]:
                bajnoksag_adatok["tabellak"][cs_nev][c] = {"p": 0, "lott": 0, "kapott": 0}

        for cs_nev, hazai, g1_in, g2_in, vendeg in bajnoksag_adatok["csoport_meccsek"]:
            gh = int(g1_in.text) if g1_in.text.isdigit() else 0
            gv = int(g2_in.text) if g2_in.text.isdigit() else 0

            t = bajnoksag_adatok["tabellak"][cs_nev]
            t[hazai]["lott"] += gh
            t[hazai]["kapott"] += gv
            t[vendeg]["lott"] += gv
            t[vendeg]["kapott"] += gh

            if gh > gv:
                t[hazai]["p"] += 3
            elif gv > gh:
                t[vendeg]["p"] += 3
            else:
                t[hazai]["p"] += 1
                t[vendeg]["p"] += 1

        tovabbjutok = []
        for cs_nev, t_data in bajnoksag_adatok["tabellak"].items():
            rendezett = sorted(t_data.items(), key=lambda x: (x[1]["p"], x[1]["lott"] - x[1]["kapott"]), reverse=True)
            tovabbjutok.append(rendezett[0][0])
            tovabbjutok.append(rendezett[1][0])

        random.shuffle(tovabbjutok)
        
        bajnoksag_adatok["kieses_nev"] = "Rájátszás"
        self.manager.get_screen('kieses_screen').general_fordulo(tovabbjutok)
        self.manager.current = 'kieses_screen'

class KiesesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        self.add_widget(self.layout)

    def general_fordulo(self, resztvevok):
        self.layout.clear_widgets()
        
        n = len(resztvevok)
        if n == 2:
            bajnoksag_adatok["kieses_nev"] = "🏆 DÖNTŐ 🏆"
        elif n == 4:
            bajnoksag_adatok["kieses_nev"] = "ELŐDÖNTŐ"
        elif n == 8:
            bajnoksag_adatok["kieses_nev"] = "NEGYEDDÖNTŐ"

        self.layout.add_widget(Label(text=f"=== {bajnoksag_adatok['kieses_nev']} ===", font_size='22sp', bold=True, color=(1, 0.8, 0.2, 1), size_hint_y=None, height=35))

        scroll = ScrollView()
        content = BoxLayout(orientation='vertical', size_hint_y=None, spacing=10)
        content.bind(minimum_height=content.setter('height'))

        bajnoksag_adatok["kieses_fordulo"] = []

        for i in range(0, n, 2):
            c1 = resztvevok[i]
            c2 = resztvevok[i+1]
            
            row = BoxLayout(orientation='horizontal', size_hint_y=None, height=40, spacing=5)
            h_label = Label(text=c1, size_hint_x=0.35, halign='right')
            g1_in = TextInput(text="0", multiline=False, input_filter='int', size_hint_x=0.15, background_color=(0.2,0.25,0.3,1), foreground_color=(1,1,1,1))
            vs = Label(text="-", size_hint_x=0.05)
            g2_in = TextInput(text="0", multiline=False, input_filter='int', size_hint_x=0.15, background_color=(0.2,0.25,0.3,1), foreground_color=(1,1,1,1))
            v_label = Label(text=c2, size_hint_x=0.35, halign='left')

            row.add_widget(h_label)
            row.add_widget(g1_in)
            row.add_widget(vs)
            row.add_widget(g2_in)
            row.add_widget(v_label)

            content.add_widget(row)
            bajnoksag_adatok["kieses_fordulo"].append((c1, g1_in, g2_in, c2))

        scroll.add_widget(content)
        self.layout.add_widget(scroll)

        self.gyoztes_label = Label(text="", size_hint_y=None, height=40, font_size='18sp', bold=True, color=(1, 0.84, 0, 1))
        self.layout.add_widget(self.gyoztes_label)

        btn_lay = BoxLayout(orientation='horizontal', size_hint_y=None, height=45, spacing=10)
        self.btn_next = zold_gomb("Következő Forduló / Győztes", self.kiszamol_tovabbjutok)
        btn_back = szurke_gomb("Vissza a Főmenübe", self.go_back)
        
        btn_lay.add_widget(self.btn_next)
        btn_lay.add_widget(btn_back)
        self.layout.add_widget(btn_lay)

    def kiszamol_tovabbjutok(self, instance):
        nyertesek = []
        for h, g1_in, g2_in, v in bajnoksag_adatok["kieses_fordulo"]:
            gh = int(g1_in.text) if g1_in.text.isdigit() else 0
            gv = int(g2_in.text) if g2_in.text.isdigit() else 0

            if gh >= gv:
                nyertesek.append(h)
            else:
                nyertesek.append(v)

        if len(nyertesek) == 1:
            self.gyoztes_label.text = f"🎉 A BAJNOKSÁG GYŐZTESE: {nyertesek[0]} 🎉"
            self.btn_next.disabled = True
        else:
            self.general_fordulo(nyertesek)

    def go_back(self, instance):
        self.manager.current = 'main_screen'

class BajnoksagApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MainScreen(name='main_screen'))
        sm.add_widget(SimaTabellaScreen(name='sima_screen'))
        sm.add_widget(CsoportScreen(name='csoport_screen'))
        sm.add_widget(KiesesScreen(name='kieses_screen'))
        return sm

if __name__ == "__main__":
    BajnoksagApp().run()
