import json
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Rectangle
import numpy as np
import matplotlib.font_manager as fm

# Configuration pour supporter les emojis
plt.rcParams['font.sans-serif'] = ['Segoe UI Emoji', 'DejaVu Sans', 'Arial']
plt.rcParams['font.family'] = 'sans-serif'

def visualize_instance(json_file):
    """
    Visualisation interactive style carte routière - Version optimisée

    Args: 
        json_file (str): Chemin vers le fichier JSON de l'instance

    Returns:
        None
    """
    # Charger les données
    try:
        with open(json_file, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Erreur : Le fichier {json_file} n'existe pas.")
        return
    
    garages = data['garages']['entities']
    depots = data['depots']['entities']
    stations = data['stations']['entities']
    trucks = data['trucks']['entities']
    zone = data['general']['zone']
    level = data['general']['level']
    
    # Calculer demandes totales
    for s in stations:
        s['total_demand'] = s['demands']['essence'] + s['demands']['gasoil']
    
    # ========== CONFIGURATION STYLE CARTE ==========
    fig, ax = plt.subplots(figsize=(16, 11))  # Hauteur augmentée pour plus d'espace
    
    # Fond de carte unifié (beige clair)
    ax.set_facecolor('#f5f1e8')
    fig.patch.set_facecolor('#ffffff')
    
    # Grille style carte routière
    ax.grid(True, linestyle='-', alpha=0.15, color='#d4c5b9', linewidth=0.8, zorder=1)
    ax.set_axisbelow(True)
    
    # Définir les marges pour la zone de dessin (en pourcentage)
    margin_percent = 0.12  # 12% de marge de chaque côté
    x_margin = zone['length'] * margin_percent
    y_margin = zone['width'] * margin_percent
    
    # Stocker les informations pour l'interactivité
    entities_info = []
    
    # ========== STATIONS (Emoji ⛽) - SANS FORME ==========
    for station in stations:
        x, y = station['position']
        
        # Emoji pompe à essence coloré en bleu
        text = ax.text(x, y, '⛽', fontsize=18, ha='center', va='center', 
                      color='#3b82f6', weight='bold',
                      zorder=6)
        
        # Informations pour le tooltip
        info_text = (f"📍 {station['id'].upper()}\n"
                    f"Position: ({x}, {y})\n"
                    f"--------------------------\n"
                    f"⛽ Essence: {station['demands']['essence']:,} L\n"
                    f"🛢️ Gasoil: {station['demands']['gasoil']:,} L\n"
                    f"📊 Total: {station['total_demand']:,} L")
        
        entities_info.append({
            'text': text,
            'info': info_text,
            'position': (x, y),
            'type': 'station'
        })
    
    # ========== DÉPÔTS (Emoji 🏭) - SANS FORME ==========
    for depot in depots:
        x, y = depot['position']
        stock_total = depot['stocks']['essence'] + depot['stocks']['gasoil']
        
        # Emoji usine coloré en orange
        text = ax.text(x, y, '🏭', fontsize=18, ha='center', va='center', 
                      color='#f97316', weight='bold',
                      zorder=6)
        
        # Informations pour le tooltip
        info_text = (f"🏭 {depot['id'].upper()}\n"
                    f"Position: ({x}, {y})\n"
                    f"--------------------------\n"
                    f"⛽ Stock Essence: {depot['stocks']['essence']:,} L\n"
                    f"🛢️ Stock Gasoil: {depot['stocks']['gasoil']:,} L\n"
                    f"📦 Stock Total: {stock_total:,} L")
        
        entities_info.append({
            'text': text,
            'info': info_text,
            'position': (x, y),
            'type': 'depot'
        })
    
    # ========== GARAGES (Emoji 🚚) - SANS FORME ==========
    for garage in garages:
        x, y = garage['position']
        
        # Emoji camion coloré en vert
        text = ax.text(x, y, '🚚', fontsize=18, ha='center', va='center', 
                      color='#22c55e', weight='bold',
                      zorder=6)
        
        # Compter les camions dans ce garage
        trucks_in_garage = [t for t in trucks if t['start_garage'] == garage['id']]
        num_trucks = len(trucks_in_garage)
        total_capacity = sum(t['capacity'] for t in trucks_in_garage)
        
        # Informations pour le tooltip
        info_text = (f"🚚 {garage['id'].upper()}\n"
                    f"Position: ({x}, {y})\n"
                    f"--------------------------\n"
                    f"Camions: {num_trucks}\n"
                    f"Capacité totale: {total_capacity:,} L")
        
        if trucks_in_garage:
            info_text += "\n\nDétail camions:"
            for t in trucks_in_garage:
                info_text += f"\n  • {t['id']}: {t['capacity']:,} L"
        
        entities_info.append({
            'text': text,
            'info': info_text,
            'position': (x, y),
            'type': 'garage'
        })
    
    # ========== ANNOTATION INTERACTIVE AVEC POSITIONNEMENT INTELLIGENT AMÉLIORÉ ==========
    annot = ax.annotate("", xy=(0, 0), xytext=(15, 15),
                       textcoords="offset points",
                       bbox=dict(boxstyle="round,pad=0.7", 
                                facecolor='#ffffff',
                                edgecolor='#334155',
                                linewidth=2,
                                alpha=0.98),
                       fontsize=9,
                       zorder=100,
                       visible=False,
                       family='sans-serif')
    
    def is_near_point(x, y, pos, radius=4):
        """Vérifie si le curseur est proche d'un point (radius réduit)"""
        return np.sqrt((x - pos[0])**2 + (y - pos[1])**2) < radius
    
    def update_annot(entity_data, event):
        """Met à jour l'annotation avec positionnement VRAIMENT intelligent"""
        pos = entity_data['position']
        annot.xy = pos
        annot.set_text(entity_data['info'])
        
        # Couleur de bordure selon le type
        colors = {
            'station': '#1e40af',
            'depot': '#c2410c',
            'garage': '#15803d'
        }
        annot.get_bbox_patch().set_edgecolor(colors.get(entity_data['type'], '#334155'))
        
        # NOUVEAU SYSTÈME: Utiliser les coordonnées de la fenêtre
        # Transformer la position de l'entité en coordonnées d'affichage
        display_coords = ax.transData.transform(pos)
        
        # Obtenir les dimensions de la fenêtre
        bbox = ax.get_window_extent()
        fig_width = bbox.width
        fig_height = bbox.height
        
        # Position relative dans la fenêtre (0 à 1)
        rel_x = display_coords[0] / fig_width
        rel_y = display_coords[1] / fig_height
        
        # Taille approximative du tooltip
        tooltip_width = 200  # pixels
        tooltip_height = 150  # pixels
        
        # Décider du positionnement en fonction de l'espace disponible
        offset_x = 15
        offset_y = 15
        
        # Ajuster horizontalement
        if display_coords[0] + tooltip_width > fig_width - 20:
            # Pas assez d'espace à droite -> placer à gauche
            offset_x = -tooltip_width - 10
        
        # Ajuster verticalement
        if display_coords[1] + tooltip_height > fig_height - 20:
            # Pas assez d'espace en haut -> placer en bas
            offset_y = -tooltip_height - 10
        
        # Cas spéciaux pour les coins
        if rel_x > 0.85 and rel_y > 0.85:  # Coin supérieur droit
            offset_x = -tooltip_width - 10
            offset_y = -tooltip_height - 10
        elif rel_x < 0.15 and rel_y > 0.85:  # Coin supérieur gauche
            offset_x = 15
            offset_y = -tooltip_height - 10
        elif rel_x > 0.85 and rel_y < 0.15:  # Coin inférieur droit
            offset_x = -tooltip_width - 10
            offset_y = 15
        
        annot.set_position((offset_x, offset_y))
        annot.set_visible(True)
    
    def hover(event):
        """Gère l'événement de survol"""
        if event.inaxes == ax and event.xdata and event.ydata:
            # Vérifier si on survole une entité
            for entity_data in entities_info:
                if is_near_point(event.xdata, event.ydata, entity_data['position']):
                    update_annot(entity_data, event)
                    fig.canvas.draw_idle()
                    return
            
            # Si aucune entité n'est survolée, cacher l'annotation
            if annot.get_visible():
                annot.set_visible(False)
                fig.canvas.draw_idle()
    
    # Connecter l'événement
    fig.canvas.mpl_connect("motion_notify_event", hover)
    
    # ========== LÉGENDE (EN DEHORS DE LA CARTE) ==========
    legend_elements = [
        plt.Line2D([0], [0], marker='o', color='w', 
                  markerfacecolor='#3b82f6', markeredgecolor='#1e40af',
                  markersize=8, markeredgewidth=2,
                  label=f'⛽ Stations ({len(stations)})', linestyle='None'),
        plt.Line2D([0], [0], marker='s', color='w', 
                  markerfacecolor='#f97316', markeredgecolor='#c2410c',
                  markersize=8, markeredgewidth=2,
                  label=f'🏭 Dépôts ({len(depots)})', linestyle='None'),
        plt.Line2D([0], [0], marker='s', color='w', 
                  markerfacecolor='#22c55e', markeredgecolor='#15803d',
                  markersize=8, markeredgewidth=2,
                  label=f'🚚 Garages ({len(garages)})', linestyle='None'),
    ]
    
    # Placer la légende à droite EN DEHORS du graphique
    legend = ax.legend(handles=legend_elements,
                      bbox_to_anchor=(1.02, 1),
                      loc='upper left',
                      fontsize=10,
                      frameon=True,
                      fancybox=False,
                      shadow=False,
                      framealpha=0.95,
                      edgecolor='#8b7355',
                      facecolor='#faf8f3',
                      title='LÉGENDE',
                      title_fontsize=10,
                      borderpad=1)
    legend.get_title().set_weight('bold')
    
    # ========== TITRE ET INFO - PLACÉS HORS DE LA ZONE DE CARTE ==========
    # Titre en haut à gauche, au-dessus de la carte
    fig.text(0.08, 0.96, 'CARTE DE DISTRIBUTION', 
           fontsize=14,
           weight='bold',
           va='top',
           color='#44403c')
    
    # Info niveau juste en dessous
    fig.text(0.08, 0.93, f'Zone: {zone["length"]} × {zone["width"]} km  •  Niveau: {level.upper()}', 
           fontsize=9,
           va='top',
           color='#78716c',
           style='italic')
    
    # Note d'interaction EN BAS, hors de la carte
    fig.text(0.5, 0.02, '💡 Survolez les entités pour voir leurs informations', 
           fontsize=9,
           ha='center',
           va='bottom',
           color='#78716c',
           style='italic',
           bbox=dict(boxstyle='round,pad=0.5', 
                    facecolor='#fef3c7',
                    edgecolor='#f59e0b',
                    alpha=0.8))
    
    # ========== ÉCHELLE - POSITIONNÉE HORS ZONE SENSIBLE ==========
    scale_x = x_margin * 0.5
    scale_y = y_margin * 0.5
    scale_length = min(20, zone['length'] * 0.15)
    
    ax.plot([scale_x, scale_x + scale_length], [scale_y, scale_y], 
           color='#44403c', linewidth=3, zorder=10)
    ax.plot([scale_x, scale_x], [scale_y - 1, scale_y + 1], 
           color='#44403c', linewidth=2, zorder=10)
    ax.plot([scale_x + scale_length, scale_x + scale_length], 
           [scale_y - 1, scale_y + 1], 
           color='#44403c', linewidth=2, zorder=10)
    ax.text(scale_x + scale_length/2, scale_y - 2.5, f'{int(scale_length)} km', 
           ha='center', fontsize=9, weight='bold', color='#44403c')
    
    # ========== BOUSSOLE - REPOSITIONNÉE HORS ZONE ==========
    compass_x = zone['length'] - x_margin * 0.5
    compass_y = y_margin * 0.5
    
    ax.annotate('N', xy=(compass_x, compass_y), 
               xytext=(compass_x, compass_y + 4),
               ha='center', fontsize=11, weight='bold', color='#44403c',
               arrowprops=dict(arrowstyle='->', lw=2, color='#44403c'),
               zorder=10)
    circle = plt.Circle((compass_x, compass_y), 2.5, 
                       color='none', ec='#44403c', linewidth=2, zorder=10)
    ax.add_patch(circle)
    
    # ========== CONFIGURATION DES AXES AVEC MARGES GÉNÉREUSES ==========
    ax.set_xlim(-x_margin, zone['length'] + x_margin)
    ax.set_ylim(-y_margin, zone['width'] + y_margin)
    ax.set_xlabel('Distance Est-Ouest (km)', fontsize=10, color='#57534e', weight='bold')
    ax.set_ylabel('Distance Nord-Sud (km)', fontsize=10, color='#57534e', weight='bold')
    
    ax.tick_params(colors='#78716c', labelsize=9)
    
    for spine in ax.spines.values():
        spine.set_edgecolor('#8b7355')
        spine.set_linewidth(2)
    
    ax.set_aspect('equal', adjustable='box')
    
    # Ajuster la position du subplot pour laisser de l'espace
    plt.subplots_adjust(left=0.08, right=0.85, top=0.90, bottom=0.08)
    plt.show()

# Utilisation
if __name__ == "__main__":
    visualize_instance('instances/instance_moyen_3.json')