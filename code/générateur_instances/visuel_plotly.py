import json
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def visualize_instance_plotly(json_file):
    """
    Visualisation interactive moderne avec Plotly
    """
    # Charger les données
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"❌ Erreur : Le fichier {json_file} n'existe pas.")
        return
    
    garages = data['garages']['entities']
    depots = data['depots']['entities']
    stations = data['stations']['entities']
    trucks = data['trucks']['entities']
    zone = data['general']['zone']
    level = data['general']['level']
    
    # Préparer les données pour chaque type d'entité
    # STATIONS
    station_x = [s['position'][0] for s in stations]
    station_y = [s['position'][1] for s in stations]
    station_text = []
    station_hover = []
    
    for s in stations:
        total = s['demands']['essence'] + s['demands']['gasoil']
        station_text.append('⛽')
        hover_text = (
            f"<b>{s['id'].upper()}</b><br>"
            f"Position: ({s['position'][0]}, {s['position'][1]})<br>"
            f"<br>"
            f"⛽ Essence: {s['demands']['essence']:,} L<br>"
            f"🛢️ Gasoil: {s['demands']['gasoil']:,} L<br>"
            f"📊 Total: {total:,} L"
        )
        station_hover.append(hover_text)
    
    # DÉPÔTS
    depot_x = [d['position'][0] for d in depots]
    depot_y = [d['position'][1] for d in depots]
    depot_text = []
    depot_hover = []
    
    for d in depots:
        total = d['stocks']['essence'] + d['stocks']['gasoil']
        depot_text.append('🏭')
        hover_text = (
            f"<b>{d['id'].upper()}</b><br>"
            f"Position: ({d['position'][0]}, {d['position'][1]})<br>"
            f"<br>"
            f"⛽ Stock Essence: {d['stocks']['essence']:,} L<br>"
            f"🛢️ Stock Gasoil: {d['stocks']['gasoil']:,} L<br>"
            f"📦 Stock Total: {total:,} L"
        )
        depot_hover.append(hover_text)
    
    # GARAGES
    garage_x = [g['position'][0] for g in garages]
    garage_y = [g['position'][1] for g in garages]
    garage_text = []
    garage_hover = []
    
    for g in garages:
        trucks_in_garage = [t for t in trucks if t['start_garage'] == g['id']]
        num_trucks = len(trucks_in_garage)
        total_capacity = sum(t['capacity'] for t in trucks_in_garage)
        
        garage_text.append('🚚')
        hover_text = (
            f"<b>{g['id'].upper()}</b><br>"
            f"Position: ({g['position'][0]}, {g['position'][1]})<br>"
            f"<br>"
            f"Camions: {num_trucks}<br>"
            f"Capacité totale: {total_capacity:,} L"
        )
        
        if trucks_in_garage:
            hover_text += "<br><br><b>Détail camions:</b><br>"
            for t in trucks_in_garage:
                hover_text += f"• {t['id']}: {t['capacity']:,} L<br>"
        
        garage_hover.append(hover_text)
    
    # Créer la figure
    fig = go.Figure()
    
    # Ajouter le fond de carte (rectangle)
    fig.add_shape(
        type="rect",
        x0=0, y0=0,
        x1=zone['length'], y1=zone['width'],
        fillcolor="#f5f1e8",
        line=dict(color="#8b7355", width=3),
        layer="below"
    )
    
    # Ajouter les stations
    fig.add_trace(go.Scatter(
        x=station_x,
        y=station_y,
        mode='text',
        text=station_text,
        textfont=dict(size=24, color='#3b82f6'),
        hovertext=station_hover,
        hoverinfo='text',
        name='⛽ Stations',
        showlegend=True
    ))
    
    # Ajouter les dépôts
    fig.add_trace(go.Scatter(
        x=depot_x,
        y=depot_y,
        mode='text',
        text=depot_text,
        textfont=dict(size=26, color='#f97316'),
        hovertext=depot_hover,
        hoverinfo='text',
        name='🏭 Dépôts',
        showlegend=True
    ))
    
    # Ajouter les garages
    fig.add_trace(go.Scatter(
        x=garage_x,
        y=garage_y,
        mode='text',
        text=garage_text,
        textfont=dict(size=26, color='#22c55e'),
        hovertext=garage_hover,
        hoverinfo='text',
        name='🚚 Garages',
        showlegend=True
    ))
    
    # Ajouter l'échelle
    scale_length = min(20, zone['length'] * 0.15)
    margin = zone['length'] * 0.05
    
    fig.add_shape(
        type="line",
        x0=margin, y0=margin,
        x1=margin + scale_length, y1=margin,
        line=dict(color="#44403c", width=4)
    )
    
    # Barres verticales de l'échelle
    fig.add_shape(
        type="line",
        x0=margin, y0=margin - 1,
        x1=margin, y1=margin + 1,
        line=dict(color="#44403c", width=3)
    )
    
    fig.add_shape(
        type="line",
        x0=margin + scale_length, y0=margin - 1,
        x1=margin + scale_length, y1=margin + 1,
        line=dict(color="#44403c", width=3)
    )
    
    # Texte de l'échelle
    fig.add_annotation(
        x=margin + scale_length/2,
        y=margin - 3,
        text=f"{int(scale_length)} km",
        showarrow=False,
        font=dict(size=11, color="#44403c", family="Arial Black")
    )
    
    # Ajouter la boussole
    compass_x = zone['length'] - margin
    compass_y = margin
    
    fig.add_annotation(
        x=compass_x,
        y=compass_y + 5,
        text="N",
        showarrow=True,
        arrowhead=2,
        arrowsize=1.5,
        arrowwidth=2,
        arrowcolor="#44403c",
        ax=0,
        ay=-30,
        font=dict(size=14, color="#44403c", family="Arial Black")
    )
    
    # Cercle de la boussole
    fig.add_shape(
        type="circle",
        x0=compass_x - 2.5, y0=compass_y - 2.5,
        x1=compass_x + 2.5, y1=compass_y + 2.5,
        line=dict(color="#44403c", width=2)
    )
    
    # Mise en page
    fig.update_layout(
        title=dict(
            text=f"<b>CARTE DE DISTRIBUTION</b><br><sub>Zone: {zone['length']} × {zone['width']} km  •  Niveau: {level.upper()}</sub>",
            x=0.5,
            xanchor='center',
            font=dict(size=20, color='#44403c')
        ),
        
        xaxis=dict(
            title="Distance Est-Ouest (km)",
            range=[-zone['length']*0.08, zone['length']*1.08],
            gridcolor='#d4c5b9',
            gridwidth=0.5,
            showgrid=True,
            zeroline=False,
            tickfont=dict(color='#78716c')
        ),
        
        yaxis=dict(
            title="Distance Nord-Sud (km)",
            range=[-zone['width']*0.08, zone['width']*1.08],
            gridcolor='#d4c5b9',
            gridwidth=0.5,
            showgrid=True,
            zeroline=False,
            scaleanchor="x",
            scaleratio=1,
            tickfont=dict(color='#78716c')
        ),
        
        plot_bgcolor='#faf8f3',
        paper_bgcolor='#ffffff',
        
        hovermode='closest',
        
        legend=dict(
            title=dict(text="<b>LÉGENDE</b>", font=dict(size=13)),
            x=1.02,
            y=1,
            xanchor='left',
            yanchor='top',
            bgcolor='#faf8f3',
            bordercolor='#8b7355',
            borderwidth=2,
            font=dict(size=11)
        ),
        
        width=1400,
        height=900,
        
        margin=dict(l=80, r=200, t=100, b=80),
        
        font=dict(family="Arial, sans-serif")
    )
    
    # Ajouter une note en bas
    fig.add_annotation(
        text="💡 Survolez les entités pour voir leurs informations détaillées",
        xref="paper", yref="paper",
        x=0.5, y=-0.08,
        showarrow=False,
        font=dict(size=11, color='#78716c'),
        bgcolor='#fef3c7',
        bordercolor='#f59e0b',
        borderwidth=1,
        borderpad=8
    )
    
    # Configuration des interactions
    config = {
        'displayModeBar': True,
        'displaylogo': False,
        'modeBarButtonsToRemove': ['lasso2d', 'select2d'],
        'toImageButtonOptions': {
            'format': 'png',
            'filename': f'carte_distribution_{level}',
            'height': 1200,
            'width': 1600,
            'scale': 2
        }
    }
    
    fig.show(config=config)

# Utilisation
if __name__ == "__main__":
    visualize_instance_plotly('instances/instance_moyen_3.json')