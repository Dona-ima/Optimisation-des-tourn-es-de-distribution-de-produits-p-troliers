import json
import random
import datetime
import math
import os

# Fonction pour générer des positions aléatoires entières dans une zone rectangulaire
def generate_position(zone_length, zone_width):
    """
    Génère des positions aléatoires entières dans une zone rectangulaire.
    
    Args:
        zone_length (float): Longueur de la zone
        zone_width (float): Largeur de la zone
    
    Returns:
        list: Position aléatoire [x, y]
    """
    x = random.randint(0, int(zone_length))
    y = random.randint(0, int(zone_width))
    return [x, y]

# Fonction pour calculer la matrice de distances euclidiennes
def compute_distances(entities):
    """
    Calcule la matrice de distances euclidiennes entre toutes les entités.
    
    Args:
        entities (dict): Dictionnaire contenant les entités
    
    Returns:
        distances (dict): Matrice de distances entre les entités
    """
    # Rassemble toutes les positions avec leurs IDs
    all_sites = {}
    for category in ['garages', 'depots', 'stations']:
        for entity in entities[category]['entities']:
            all_sites[entity['id']] = entity['position']
    
    distances = {}
    for id1, pos1 in all_sites.items():
        distances[id1] = {}
        for id2, pos2 in all_sites.items():
            if id1 != id2:
                dx = pos1[0] - pos2[0]
                dy = pos1[1] - pos2[1]
                dist = abs(dx)+abs(dy)
                distances[id1][id2] = dist
    return distances

# Paramètres par défaut pour chaque niveau de difficulté
DEFAULT_PARAMS = {
    'facile': {
        'num_garages': 3,
        'num_depots': 2,
        'num_stations': 5,
        'num_trucks': 4,
        'zone_length': 100.0,
        'zone_width': 100.0,
        'truck_capacity_min': 5000,
        'truck_capacity_max': 10000,
        'depot_stock_min': 10000,
        'depot_stock_max': 20000,
        'station_demand_min': 1000,
        'station_demand_max': 3000,
        'stock_multiplier': 1.5  # Stocks totaux = multiplier * demandes totales
    },
    'moyen': {
        'num_garages': 5,
        'num_depots': 3,
        'num_stations': 15,
        'num_trucks': 8,
        'zone_length': 200.0,
        'zone_width': 200.0,
        'truck_capacity_min': 4000,
        'truck_capacity_max': 15000,
        'depot_stock_min': 8000,
        'depot_stock_max': 25000,
        'station_demand_min': 500,
        'station_demand_max': 4000,
        'stock_multiplier': 1.2
    },
    'difficile': {
        'num_garages': 8,
        'num_depots': 5,
        'num_stations': 30,
        'num_trucks': 15,
        'zone_length': 300.0,
        'zone_width': 300.0,
        'truck_capacity_min': 2000,
        'truck_capacity_max': 20000,
        'depot_stock_min': 5000,
        'depot_stock_max': 30000,
        'station_demand_min': 200,
        'station_demand_max': 5000,
        'stock_multiplier': 1.05
    }
}

# Fonction principale pour générer une instance
def generate_instance(level='facile', seed=None, custom_params=None):
    """
    Génère une instance avec des paramètres par défaut ou personnalisés.
    
    Args:
        level (str): Niveau de difficulté de l'instance
        seed (int): Seed pour la génération aléatoire
        custom_params (dict): Paramètres personnalisés
    
    Returns:
        instance (dict): Instance générée
    """
    if seed is not None:
        random.seed(seed)
    
    params = DEFAULT_PARAMS.get(level, DEFAULT_PARAMS['facile'])
    if custom_params:
        params.update(custom_params)
    
    # Générer les garages
    garages = {
        'number': params['num_garages'],
        'entities': []
    }
    for i in range(1, params['num_garages'] + 1):
        garages['entities'].append({
            'id': f'garage_{i}',
            'position': generate_position(params['zone_length'], params['zone_width'])
        })
    
    # Générer les dépôts avec stocks variables
    depots = {
        'number': params['num_depots'],
        'entities': []
    }
    # Préparer les stocks (seront ajustés après les demandes)
    temp_stocks_essence = [0] * params['num_depots']
    temp_stocks_gasoil = [0] * params['num_depots']
    for i in range(1, params['num_depots'] + 1):
        depots['entities'].append({
            'id': f'depot_{i}',
            'position': generate_position(params['zone_length'], params['zone_width']),
            'stocks': {'essence': 0, 'gasoil': 0}  # Placeholder
        })
    
    # Générer les stations avec demandes (0 ou positive, pour 1 ou 2 produits)
    stations = {
        'number': params['num_stations'],
        'entities': []
    }
    total_demand_essence = 0
    total_demand_gasoil = 0
    for i in range(1, params['num_stations'] + 1):
        # Décider aléatoirement si demande pour essence, gasoil, ou les deux
        demand_essence = random.randint(params['station_demand_min'], params['station_demand_max']) if random.random() > 0.2 else 0
        demand_gasoil = random.randint(params['station_demand_min'], params['station_demand_max']) if random.random() > 0.2 else 0
        if demand_essence == 0 and demand_gasoil == 0:  # Assurer au moins un produit
            if random.random() > 0.5:
                demand_essence = random.randint(params['station_demand_min'], params['station_demand_max'])
            else:
                demand_gasoil = random.randint(params['station_demand_min'], params['station_demand_max'])
        
        total_demand_essence += demand_essence
        total_demand_gasoil += demand_gasoil
        
        stations['entities'].append({
            'id': f'station_{i}',
            'position': generate_position(params['zone_length'], params['zone_width']),
            'demands': {'essence': demand_essence, 'gasoil': demand_gasoil}
        })
    
    # Assigner les stocks aux dépôts (variables, total >= multiplier * demandes)
    remaining_essence = int(total_demand_essence * params['stock_multiplier'])
    remaining_gasoil = int(total_demand_gasoil * params['stock_multiplier'])
    for i in range(params['num_depots']):
        # Assigner une portion aléatoire, laisser le reste pour les suivants
        if i < params['num_depots'] - 1:
            # S'assurer que min <= max
            max_essence = min(params['depot_stock_max'], remaining_essence)
            max_gasoil = min(params['depot_stock_max'], remaining_gasoil)
            min_essence = min(params['depot_stock_min'], max_essence)
            min_gasoil = min(params['depot_stock_min'], max_gasoil)
            
            stock_essence = random.randint(min_essence, max_essence) if min_essence <= max_essence else max_essence
            stock_gasoil = random.randint(min_gasoil, max_gasoil) if min_gasoil <= max_gasoil else max_gasoil
        else:
            stock_essence = remaining_essence
            stock_gasoil = remaining_gasoil
        remaining_essence -= stock_essence
        remaining_gasoil -= stock_gasoil
        
        depots['entities'][i]['stocks']['essence'] = stock_essence
        depots['entities'][i]['stocks']['gasoil'] = stock_gasoil
    
    # Générer les camions avec capacités variables et garage de départ aléatoire
    trucks = {
        'number': params['num_trucks'],
        'entities': []
    }
    garage_ids = [g['id'] for g in garages['entities']]
    for i in range(1, params['num_trucks'] + 1):
        capacity = random.randint(params['truck_capacity_min'], params['truck_capacity_max'])
        start_garage = random.choice(garage_ids)
        trucks['entities'].append({
            'id': f'truck_{i}',
            'start_garage': start_garage,
            'capacity': capacity
        })
    
    # Assembler l'instance
    instance = {
        'general': {
            'level': level,
            'generated_on': datetime.date.today().strftime('%Y-%m-%d'),
            'seed': seed,
            'zone': {
                'length': params['zone_length'],
                'width': params['zone_width']
            }
        },
        'garages': garages,
        'depots': depots,
        'stations': stations,
        'trucks': trucks,
        'distances': compute_distances({'garages': garages, 'depots': depots, 'stations': stations})
    }
    
    return instance

# Fonction pour sauvegarder l'instance en JSON
def save_instance(instance, filename):
    """
    Sauvegarde l'instance dans le dossier instances à la racine du projet.
    
    Args:
        instance (dict): Instance à sauvegarder
        filename (str): Nom du fichier de sauvegarde
    
    Returns:
        str: Chemin complet du fichier de sauvegarde
    """
    # Chemin vers le dossier 'instances' dans le dossier racine du projet
    output_dir = 'instances' 
    os.makedirs(output_dir, exist_ok=True) # Crée le dossier s'il n'existe pas
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(instance, f, indent=4, ensure_ascii=False)
    return filepath

def generate_default_instances():
    """
    Génère plusieurs instances avec des paramètres par défaut qui sont stockées dans le dossier instances à la racine du projet.
    
    Returns:
        None
    """
    levels = ['facile', 'facile', 'moyen', 'moyen', 'difficile']
    for i, level in enumerate(levels, 1):
        instance = generate_instance(level=level, seed=42 + i)  # Seed différent pour variété
        filename = f'instance_{level}_{i}.json'
        save_instance(instance, filename)
        print(f'Instance générée et sauvegardée : {filename}')

def generate_custom_instance(level, params):
    """
    Génère une instance avec des paramètres personnalisés et la sauvegarde dans le dossier instances à la racine du projet.
    
    Args:
        level (str): Niveau de difficulté de l'instance
        params (dict): Dictionnaire des paramètres de l'instance
            Structure de params: 
                {
                    'num_garages': int,
                    'num_depots': int,
                    'num_stations': int,
                    'num_trucks': int,
                    'zone_length': int,
                    'zone_width': int,
                    'garage_stock_min': int,
                    'garage_stock_max': int,
                    'depot_stock_min': int,
                    'depot_stock_max': int,
                    'stock_multiplier': float,
                    'station_demand_min': int,
                    'station_demand_max': int,
                    'truck_capacity_min': int,
                    'truck_capacity_max': int
                }
    
    Returns:
        None
    """
    instance = generate_instance(level=level, params=params)
    filename = f'instance_{level}_custom.json'
    save_instance(instance, filename)
    print(f'Instance générée et sauvegardée : {filename}')
    
# Utilisation
if __name__ == "__main__":
    choix = input("Voulez-vous générer des instances par défaut (1) ou une instance personnalisée (2) ? ")
    if choix == "1":
        generate_default_instances()
    elif choix == "2":
        level = input("Entrez le niveau de difficulté (facile, moyen, difficile) : ")
        params = {
            'num_garages': int(input("Entrez le nombre de garages : ")),
            'num_depots': int(input("Entrez le nombre de dépôts : ")),
            'num_stations': int(input("Entrez le nombre de stations : ")),
            'num_trucks': int(input("Entrez le nombre de camions : ")),
            'zone_length': int(input("Entrez la longueur de la zone : ")),
            'zone_width': int(input("Entrez la largeur de la zone : ")),
            'garage_stock_min': int(input("Entrez le stock minimum des garages : ")),
            'garage_stock_max': int(input("Entrez le stock maximum des garages : ")),
            'depot_stock_min': int(input("Entrez le stock minimum des dépôts : ")),
            'depot_stock_max': int(input("Entrez le stock maximum des dépôts : ")),
            'stock_multiplier': float(input("Entrez le multiplicateur de stock : ")),
            'station_demand_min': int(input("Entrez la demande minimum des stations : ")),
            'station_demand_max': int(input("Entrez la demande maximum des stations : ")),
            'truck_capacity_min': int(input("Entrez la capacité minimum des camions : ")),
            'truck_capacity_max': int(input("Entrez la capacité maximum des camions : "))
        }
        generate_custom_instance(level, params)
    else:
        print("Choix invalide.")
        