from pathlib import Path
import folium
import networkx as nx
import osmnx as ox

def generar_mapa_ruta(
    paradas_en_orden: list[dict],
    ruta_grafo_path: str = "Equipo_3_TaxiAndes/datos_mapa/grafo_taxiandes_drive.graphml",
    salida_html: str = "mapa_ruta_taxiandes.html",
) -> str:
    """
    Genera un mapa HTML con folium mostrando las paradas numeradas y la ruta
    calculada sobre el grafo vial de Quito (si hay grafo y nodos).
    Cada elemento en paradas_en_orden debe tener: nombre, lat, lon (opcional: detalle).
    """
    if not paradas_en_orden:
        m = folium.Map(location=[-0.2201, -78.5123], zoom_start=12)
        m.save(salida_html)
        return salida_html

    lat_inicial = float(paradas_en_orden[0]["lat"])
    lon_inicial = float(paradas_en_orden[0]["lon"])
    m = folium.Map(location=[lat_inicial, lon_inicial], zoom_start=13)

    grafo_file = Path(ruta_grafo_path)
    if grafo_file.exists() and len(paradas_en_orden) >= 2:
        G = ox.load_graphml(str(grafo_file))
        nodos = [
            ox.distance.nearest_nodes(G, float(p["lon"]), float(p["lat"]))
            for p in paradas_en_orden
        ]
        coords_ruta = []
        for i in range(len(nodos) - 1):
            tramo = nx.shortest_path(G, nodos[i], nodos[i + 1], weight="length")
            for n in tramo:
                pt = (G.nodes[n]["y"], G.nodes[n]["x"])
                if not coords_ruta or coords_ruta[-1] != pt:
                    coords_ruta.append(pt)
        if coords_ruta:
            folium.PolyLine(coords_ruta, weight=5, color="#1d4ed8", opacity=0.85).add_to(m)

    for idx, p in enumerate(paradas_en_orden, start=1):
        lat = float(p["lat"])
        lon = float(p["lon"])
        nombre = p.get("nombre", f"Parada {idx}")
        detalle = p.get("detalle", "")
        maps_url = f"https://www.google.com/maps?q={lat},{lon}"
        popup_html = (
            f"<b>{idx}. {nombre}</b>"
            + (f"<br>{detalle}" if detalle else "")
            + f"<br><a href='{maps_url}' target='_blank'>Abrir en Google Maps</a>"
        )
        folium.Marker(
            [lat, lon],
            tooltip=f"{idx}. {nombre}",
            popup=folium.Popup(popup_html, max_width=260),
            icon=folium.DivIcon(
                html=(
                    "<div style='background:#1d4ed8;color:white;border:2px solid white;"
                    "border-radius:50%;width:26px;height:26px;line-height:26px;"
                    "text-align:center;font-weight:bold;font-size:13px;"
                    "box-shadow:0 1px 4px rgba(0,0,0,0.4)'>"
                    f"{idx}</div>"
                )
            ),
        ).add_to(m)

    m.save(salida_html)
    return salida_html
