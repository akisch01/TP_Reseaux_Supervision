import pygame
import time
from src.modbus_service import ModbusService
from src.etat_procede import EtatProcede
from src.historique_csv import HistoriqueCSV

# Configuration IHM (Résolution imposée par le confort visuel, 1300x800)
WIDTH, HEIGHT = 1300, 800
FPS = 30

class SupervisionGUI:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Supervision Industrielle - SCADA")
        self.clock = pygame.time.Clock()
        
        self.modbus = ModbusService()
        self.state = EtatProcede()
        self.logger = HistoriqueCSV()
        
        # Typographie industrielle (Sans-serif claire)
        self.font_title = pygame.font.SysFont("Arial", 26, bold=True)
        self.font_header = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_std = pygame.font.SysFont("Arial", 16)
        self.font_data = pygame.font.SysFont("Consolas", 18, bold=True) # Pour les chiffres

        # Palette ISA-101 (High Performance HMI : fond neutre, couleurs pour l'état)
        self.c = {
            "bg_app": (210, 215, 220),       # Gris très clair
            "bg_panel": (235, 235, 235),     # Gris presque blanc
            "border": (130, 130, 130),       # Gris moyen
            "text": (40, 40, 40),            # Anthracite (meilleur contraste que noir pur)
            "fluid_org": (210, 150, 70),     # Orange désaturé
            "fluid_app": (170, 190, 130),    # Pomme désaturé
            "fluid_mix": (210, 130, 60),     # Mélange désaturé
            "state_run": (100, 180, 100),    # Vert doux
            "state_stop": (180, 180, 180),   # Gris
            "alarm": (220, 50, 50),          # Rouge alerte
            "input_bg": (255, 255, 255),
            "input_sel": (70, 130, 180)      # Bleu focus
        }

        self.running = True
        self.input_active = None
        self.input_values = {"d1": "", "d2": "", "d3": ""}

    def draw_panel(self, x, y, w, h, title):
        """Dessine un panneau de contrôle style industriel."""
        # Ombre légère
        pygame.draw.rect(self.screen, (190, 190, 190), (x+3, y+3, w, h), border_radius=4)
        # Panneau principal
        pygame.draw.rect(self.screen, self.c["bg_panel"], (x, y, w, h), border_radius=4)
        pygame.draw.rect(self.screen, self.c["border"], (x, y, w, h), 1, border_radius=4)
        # En-tête du panneau
        pygame.draw.rect(self.screen, (220, 220, 220), (x, y, w, 30), border_top_left_radius=4, border_top_right_radius=4)
        pygame.draw.line(self.screen, self.c["border"], (x, y+30), (x+w, y+30))
        surf = self.font_header.render(title, True, self.c["text"])
        self.screen.blit(surf, (x + 15, y + 5))

    def draw_industrial_tank(self, x, y, w, h, level_pct, label, fluid_color):
        """Jauge haute performance avec seuils."""
        # Fond de la cuve (vide)
        pygame.draw.rect(self.screen, (250, 250, 250), (x, y, w, h))
        
        # Fluide
        fill_h = int(h * (level_pct / 100.0))
        if fill_h > 0:
            pygame.draw.rect(self.screen, fluid_color, (x, y + h - fill_h, w, fill_h))
            
        # Cadre extérieur renforcé
        pygame.draw.rect(self.screen, self.c["text"], (x, y, w, h), 2)
        
        # Lignes de graduation (0, 25, 50, 75, 100)
        for i in range(5):
            ly = y + h - int(h * (i * 25 / 100.0))
            pygame.draw.line(self.screen, self.c["border"], (x - 5, ly), (x, ly), 2)
            
        # Seuil d'alarme haut (98%) - Petit triangle rouge
        aly = y + h - int(h * 0.98)
        pygame.draw.polygon(self.screen, self.c["alarm"], [(x-10, aly-5), (x, aly), (x-10, aly+5)])

        # Label et valeur
        lbl_surf = self.font_std.render(label, True, self.c["text"])
        self.screen.blit(lbl_surf, (x + w//2 - lbl_surf.get_width()//2, y - 25))
        
        val_surf = self.font_data.render(f"{level_pct:.1f} %", True, self.c["text"])
        # Fond semi-transparent pour la valeur si elle est sur le fluide
        val_rect = val_surf.get_rect(center=(x + w//2, y + h//2))
        pygame.draw.rect(self.screen, (255,255,255, 200), val_rect.inflate(10, 4))
        self.screen.blit(val_surf, val_rect)

    def draw_industrial_pump(self, x, y, label, active):
        """Symbole de pompe normalisé (cercle + triangle de direction)."""
        color = self.c["state_run"] if active else self.c["state_stop"]
        
        # Corps de la pompe
        pygame.draw.circle(self.screen, color, (x, y), 22)
        pygame.draw.circle(self.screen, self.c["text"], (x, y), 22, 2)
        
        # Symbole interne (Triangle)
        pygame.draw.polygon(self.screen, self.c["text"], [(x-8, y-8), (x+10, y), (x-8, y+8)])
        
        # Étiquette
        lbl_surf = self.font_header.render(label, True, self.c["text"])
        self.screen.blit(lbl_surf, (x - lbl_surf.get_width()//2, y - 45))
        
        # État texte (RUN/STOP)
        state_txt = "RUN" if active else "STOP"
        st_surf = self.font_std.render(state_txt, True, self.c["text"])
        self.screen.blit(st_surf, (x - st_surf.get_width()//2, y + 25))

    def run(self):
        self.modbus.connecter()
        
        while self.running:
            # 1. Mise à jour de l'état (Section 10)
            self.state.lire_etat(self.modbus)
            self.logger.enregistrer_historique(self.state.data)

            # --- GESTION ÉVÉNEMENTS ---
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = event.pos
                    # Section 19 : Empêcher les commandes si communication perdue
                    if self.state.data["communication_ok"]:
                        # Boutons Commandes
                        if pygame.Rect(50, 680, 120, 40).collidepoint(pos): self.modbus.ecrire_bit(201, True)
                        if pygame.Rect(190, 680, 150, 40).collidepoint(pos): self.modbus.ecrire_bit(202, True)
                        if pygame.Rect(360, 680, 120, 40).collidepoint(pos): self.modbus.ecrire_bit(202, False)
                        
                        # Champs de saisie (Inputs encastrés)
                        self.input_active = None
                        if pygame.Rect(1150, 200, 70, 28).collidepoint(pos): self.input_active = "d1"
                        elif pygame.Rect(1150, 240, 70, 28).collidepoint(pos): self.input_active = "d2"
                        elif pygame.Rect(1150, 280, 70, 28).collidepoint(pos): self.input_active = "d3"
                    else:
                        self.input_active = None # Désactiver toute saisie

                if event.type == pygame.KEYDOWN:
                    # Si on est en train de taper dans un champ de texte
                    if self.input_active:
                        if event.key == pygame.K_RETURN:
                            val_str = self.input_values[self.input_active]
                            if self.state.valider_debit(val_str):
                                val = int(val_str)
                                adr = {"d1": 11, "d2": 12, "d3": 13}[self.input_active]
                                self.modbus.ecrire_registre(adr, val)
                                # Supprimer l'alarme de refus si elle existe
                                self.state.data["alarmes"] = [a for a in self.state.data["alarmes"] if "Valeur utilisateur" not in a]
                            self.input_values[self.input_active] = ""
                            self.input_active = None
                        elif event.key == pygame.K_ESCAPE:
                            self.input_active = None # Annuler la saisie
                        elif event.key == pygame.K_BACKSPACE:
                            self.input_values[self.input_active] = self.input_values[self.input_active][:-1]
                        elif event.unicode.isdigit() and len(self.input_values[self.input_active]) < 4:
                            self.input_values[self.input_active] += event.unicode
                    # Si on n'est pas dans un champ, on écoute les raccourcis globaux
                    else:
                        if self.state.data["communication_ok"]:
                            if event.key == pygame.K_m: self.modbus.ecrire_bit(201, True)
                            elif event.key == pygame.K_a: self.modbus.ecrire_bit(202, True)
                            elif event.key == pygame.K_r: self.modbus.ecrire_bit(202, False)
                            elif event.key in [pygame.K_1, pygame.K_KP1]: self.input_active = "d1"
                            elif event.key in [pygame.K_2, pygame.K_KP2]: self.input_active = "d2"
                            elif event.key in [pygame.K_3, pygame.K_KP3]: self.input_active = "d3"

            # --- DESSIN ---
            self.screen.fill(self.c["bg_app"])
            
            # Bandeau Supérieur
            pygame.draw.rect(self.screen, self.c["text"], (0, 0, WIDTH, 50))
            title = self.font_title.render("SCADA - UNITÉ DE PRODUCTION DE JUS", True, (255,255,255))
            self.screen.blit(title, (20, 10))
            
            # Indicateur Communication
            com_ok = self.state.data["communication_ok"]
            pygame.draw.rect(self.screen, self.c["state_run"] if com_ok else self.c["alarm"], (WIDTH - 180, 10, 160, 30), border_radius=4)
            com_txt = self.font_header.render("LIAISON API OK" if com_ok else "DÉFAUT LIAISON", True, (255,255,255))
            self.screen.blit(com_txt, (WIDTH - 170, 15))

            # --- SYNOPTIQUE ---
            self.draw_panel(30, 70, 850, 520, "VUE PROCÉDÉ (P&ID)")
            
            # Lignes de tuyauterie (Dessinées avant pour passer derrière)
            pipe_color = (100, 100, 100)
            pygame.draw.lines(self.screen, pipe_color, False, [(250, 180), (250, 220), (350, 220), (350, 320)], 6)
            pygame.draw.lines(self.screen, pipe_color, False, [(650, 180), (650, 220), (550, 220), (550, 320)], 6)
            pygame.draw.lines(self.screen, pipe_color, False, [(450, 480), (450, 550)], 6)
            
            # Animation fluide (petits carrés qui avancent si pompe tourne)
            t = (pygame.time.get_ticks() // 50) % 20
            if self.state.data["p1"]: pygame.draw.circle(self.screen, self.c["fluid_org"], (300 + t, 220), 4)
            if self.state.data["p2"]: pygame.draw.circle(self.screen, self.c["fluid_app"], (600 - t, 220), 4)
            if self.state.data["p3"]: pygame.draw.circle(self.screen, self.c["fluid_mix"], (450, 500 + t), 4)

            # Cuves
            self.draw_industrial_tank(200, 130, 100, 80, 100 if self.state.data["systeme"] else 0, "TK-100 (Orange)", self.c["fluid_org"])
            self.draw_industrial_tank(600, 130, 100, 80, 100 if self.state.data["systeme"] else 0, "TK-200 (Pomme)", self.c["fluid_app"])
            self.draw_industrial_tank(380, 320, 140, 180, self.state.data["niveau_pct"], "TK-300 (Mélangeur)", self.c["fluid_mix"])
            
            # Pompes
            self.draw_industrial_pump(300, 220, "P-101", self.state.data["p1"])
            self.draw_industrial_pump(600, 220, "P-201", self.state.data["p2"])
            self.draw_industrial_pump(450, 550, "P-301", self.state.data["p3"])

            # Encart Phase
            phase_bg = self.c["bg_panel"]
            pygame.draw.rect(self.screen, phase_bg, (370, 90, 160, 35), border_radius=4)
            pygame.draw.rect(self.screen, self.c["border"], (370, 90, 160, 35), 1, border_radius=4)
            ph_txt = self.font_header.render(self.state.data['phase'], True, self.c["text"])
            self.screen.blit(ph_txt, (370 + 80 - ph_txt.get_width()//2, 98))

            # --- DONNÉES TEMPS RÉEL ---
            self.draw_panel(900, 70, 370, 350, "TABLE DE VARIABLES (TAGS)")
            
            # Headers tableau
            self.screen.blit(self.font_std.render("TAG", True, self.c["border"]), (920, 110))
            self.screen.blit(self.font_std.render("ADR.", True, self.c["border"]), (1030, 110))
            self.screen.blit(self.font_std.render("VALEUR", True, self.c["border"]), (1100, 110))
            self.screen.blit(self.font_std.render("CONSIGNE", True, self.c["border"]), (1180, 110))
            pygame.draw.line(self.screen, self.c["border"], (910, 130), (1260, 130))

            vars_list = [
                ("Niveau Brut", "30", f"{int(self.state.data['niveau'])}", None),
                ("État Marche", "302", "ON" if self.state.data["systeme"] else "OFF", None),
                ("Débit Orange (1)", "11", f"{int(self.state.data['debit_1'])}", "d1"),
                ("Débit Pomme (2)", "12", f"{int(self.state.data['debit_2'])}", "d2"),
                ("Débit Sortie (3)", "13", f"{int(self.state.data['debit_3'])}", "d3"),
            ]
            
            y_v = 150
            for desc, adr, val, input_key in vars_list:
                self.screen.blit(self.font_std.render(desc, True, self.c["text"]), (920, y_v))
                self.screen.blit(self.font_std.render(adr, True, self.c["border"]), (1035, y_v))
                self.screen.blit(self.font_data.render(val, True, self.c["text"]), (1100, y_v))
                
                # Zone de consigne
                if input_key:
                    rect = pygame.Rect(1180, y_v - 4, 70, 26)
                    active = (self.input_active == input_key)
                    pygame.draw.rect(self.screen, self.c["input_bg"], rect)
                    # Effet "encastré"
                    pygame.draw.line(self.screen, (100,100,100), rect.topleft, rect.topright)
                    pygame.draw.line(self.screen, (100,100,100), rect.topleft, rect.bottomleft)
                    pygame.draw.rect(self.screen, self.c["input_sel"] if active else self.c["border"], rect, 2)
                    
                    inp_val = self.input_values[input_key]
                    self.screen.blit(self.font_data.render(inp_val, True, self.c["text"]), (1185, y_v))
                
                y_v += 40

            # --- GESTION ALARMES ---
            self.draw_panel(900, 440, 370, 320, "JOURNAL DES ALARMES")
            y_a = 485
            if not self.state.data["alarmes"]:
                self.screen.blit(self.font_header.render("SYSTÈME NOMINAL - 0 DÉFAUT", True, self.c["state_run"]), (930, y_a))
            else:
                # Clignotement si alarme
                if (pygame.time.get_ticks() // 500) % 2 == 0:
                    pygame.draw.rect(self.screen, self.c["alarm"], (900, 440, 370, 30), border_top_left_radius=4, border_top_right_radius=4)
                    self.screen.blit(self.font_header.render("JOURNAL DES ALARMES", True, (255,255,255)), (915, 445))

                for alm in self.state.data["alarmes"][:8]:
                    pygame.draw.rect(self.screen, self.c["alarm"], (915, y_a, 10, 10))
                    self.screen.blit(self.font_std.render(alm, True, self.c["alarm"]), (935, y_a - 4))
                    y_a += 30

            # --- PUPITRE OPÉRATEUR ---
            self.draw_panel(30, 610, 850, 150, "PUPITRE DE COMMANDE")
            
            def draw_btn(x, y, w, h, text, base_col):
                rect = pygame.Rect(x, y, w, h)
                # Effet relief (bouton industriel)
                pygame.draw.rect(self.screen, base_col, rect, border_radius=3)
                pygame.draw.rect(self.screen, (255,255,255), rect, 1, border_radius=3) # Highlight
                pygame.draw.rect(self.screen, (100,100,100), (x+1, y+h-2, w-2, 2))     # Shadow
                
                txt_surf = self.font_header.render(text, True, self.c["text"])
                self.screen.blit(txt_surf, (x + w//2 - txt_surf.get_width()//2, y + h//2 - txt_surf.get_height()//2))
                return rect

            draw_btn(50, 660, 150, 50, "DÉMARRER (M)", (180, 220, 180))
            draw_btn(220, 660, 190, 50, "ARRÊT URGENCE (A)", (220, 130, 130))
            draw_btn(430, 660, 150, 50, "ACQUITTER (R)", (200, 200, 200))

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        self.modbus.deconnecter()

if __name__ == "__main__":
    app = SupervisionGUI()
    app.run()
