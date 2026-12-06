import os
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(
    page_title="The AmberGhost Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container {
        max-width: 1640px;
        padding: 1.75rem 2.25rem 3rem;
    }
    [data-testid="stMetric"] {
        min-height: 5.5rem;
        padding: 0.75rem 1rem;
        border: 1px solid rgba(120, 130, 150, 0.22);
        border-radius: 0.6rem;
        background: rgba(120, 130, 150, 0.05);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DEFAULT_DATA_DIR = Path(
    os.environ.get(
        "UESS_DATA_DIR",
        str(Path(__file__).resolve().parent),
    )
)
DEFAULT_REPORT_PATH = Path(
    os.environ.get(
        "UESS_REPORT_PATH",
        str(Path(__file__).resolve().parent / "uess_isel_escalation_and_audit_findings.md"),
    )
)

# =============================================================================
# OFFICIAL SSEMS GOVERNING GEOSPATIAL & RELATIONAL LEDGERS (Clusters 1-5)
# =============================================================================
SSEMS_CLUSTERS = {
    "Cluster 1": "Cluster 1: The Southern Transit Line (Balkan Peninsula Anchor)",
    "Cluster 2": "Cluster 2: The Littoral Choke Points (Baltic, North Sea, & Channels)",
    "Cluster 3": "Cluster 3: The Contested Boundary (Russian Northwest Flank)",
    "Cluster 4": "Cluster 4: The Deep-Ocean Corridors (High North & GIUK Gap)",
    "Cluster 5": "Cluster 5: The Transatlantic Terminal Hub (United States)",
}

SSEMS_SPATIAL_NODES = pd.DataFrame([
    ("Cluster 1", "NODE-CL01-001", "Souda Bay NSA / Marathi Pier", 35.4833, 24.1167, "Southern Transit Anchor"),
    ("Cluster 1", "NODE-CL01-002", "Rijeka Port Approaches / Krk Island", 45.2167, 14.5333, "Southern Transit Anchor"),
    ("Cluster 1", "NODE-CL01-003", "Koper Port Terminal / Slovenian Istria", 45.5500, 13.7333, "Southern Transit Anchor"),
    ("Cluster 2", "NODE-CL02-001", "Mariehamn Perimeter Choke / Aland Islands", 60.1000, 19.9333, "Littoral Choke Point"),
    ("Cluster 2", "NODE-CL02-002", "Visby Port / Slite Slingshot - Gotland County", 57.6333, 18.2833, "Littoral Choke Point"),
    ("Cluster 2", "NODE-CL02-003", "Oresund Channel Corridor / Bornholm Node", 55.1167, 14.7000, "Littoral Choke Point"),
    ("Cluster 2", "NODE-CL02-004", "Kiel Canal Entry Vector / Schleswig-Holstein", 54.3333, 10.1333, "Littoral Choke Point"),
    ("Cluster 2", "NODE-CL02-005", "Portsmouth Naval Complex / The Solent", 50.8000, -1.1000, "Littoral Choke Point"),
    ("Cluster 2", "NODE-CL02-006", "Brest Naval Base Grid / Brittany Littoral", 48.3833, -4.5000, "Littoral Choke Point"),
    ("Cluster 3", "NODE-CL03-001", "Severomorsk HQ / Guba Okolnaya Depot", 69.0667, 33.4167, "Contested Boundary"),
    ("Cluster 3", "NODE-CL03-002", "Gadzhiyevo Naval Base / Sayda Bay Sanctuary", 69.2500, 33.3167, "Contested Boundary"),
    ("Cluster 3", "NODE-CL03-003", "Andreeva Bay Fuel Storage Facility", 69.4500, 32.4000, "Contested Boundary"),
    ("Cluster 3", "NODE-CL03-004", "Olenya Air Base Long-Range Bomber Depot", 68.1500, 33.4667, "Contested Boundary"),
    ("Cluster 3", "NODE-CL03-005", "Garrison Porsanger Screen / Finnmark", 70.0500, 24.9500, "Contested Boundary"),
    ("Cluster 4", "NODE-CL04-001", "NAS Keflavik / IUSS Array Processor", 63.9833, -22.6167, "Deep-Ocean Sensor Node"),
    ("Cluster 4", "NODE-CL04-002", "Pituffik Space Base / 12th SWS Phased Array", 76.5333, -68.7000, "Deep-Ocean Sensor Node"),
    ("Cluster 4", "NODE-CL04-003", "Svalbard Outpost Radar / Longyearbyen Perimeter", 78.2167, 15.6333, "Deep-Ocean Sensor Node"),
    ("Cluster 5", "NODE-CL05-001", "SUBASE New London / Groton Propulsion Maintenance", 41.3833, -72.0833, "Transatlantic Terminal Hub"),
    ("Cluster 5", "NODE-CL05-002", "Naval Station Norfolk Terminal Hub", 36.9333, -76.3167, "Transatlantic Terminal Hub"),
], columns=["Cluster", "Node ID", "Installation / Node", "Latitude", "Longitude", "Role"])

SSEMS_CAMPAIGNS = pd.DataFrame([
    ("Cluster 1", "Operation Sea Guardian", "NATO JFC Naples", "Maritime Situational Awareness Baseline"),
    ("Cluster 2", "Baltic Air Policing (BAP)", "NATO CAOC Uedem", "Alpha Scramble Response / Vd Triggers"),
    ("Cluster 2", "SNMG1 Infrastructure Patrols", "Allied Maritime Command", "Undersea Critical Infrastructure Security"),
    ("Cluster 3", "Operation Eastern Sentry", "NATO Joint Force Command", "Frontier Multi-Domain Radar Integration"),
    ("Cluster 3", "Northern Flank Maritime Posture", "Regional Northern Fleet Command", "Domain-Stratified Infrastructure Scaling (Vk)"),
    ("Cluster 4", "Iceland Air Policing", "NATO Allied Air Command", "GIUK Gap Chokepoint Coverage / ASW Focus"),
    ("Cluster 4", "Subsurface Interdiction Screen", "COMSUBFOR / Allied Sub Auth", "Deep Oceanic Transit Lane Ingestion"),
    ("Cluster 5", "Operation Noble Eagle", "NORAD / US Northern Command", "Domestic Command Base Protection Gate"),
], columns=["Cluster", "Campaign / Operation", "Primary Command Entity", "Model Predictive Target"])

SSEMS_THREATS = pd.DataFrame([
    ("Cluster 1", "State-Aligned Information Networks", "Southern Energy Corridor Narratives: Coordinated information campaigns targeting energy corridors and pipeline construction nodes.", "Socio-Cultural: Regional religious-cultural networks. Language: Serbian / Croatian / Greek variants.", "Leverages shared cultural identity to reduce institutional trust in European security and infrastructure integration."),
    ("Cluster 1", "Transnational Maritime Proxy Networks", "Maritime Bottleneck Pressure: Irregular traffic manipulation through Aegean and Ionian maritime choke points.", "Socio-Cultural: Cross-regional socio-political divides. Language: Arabic / Levantine / Farsi.", "Exploits maritime border complexity to strain localized coast guard monitoring and test regional coordination thresholds."),
    ("Cluster 2", "Subsea & Littoral Disruption Vectors", "Baltic Infrastructure Probing: Anchor-drag incidents and subsea cable anomalies near Gotland and Bornholm.", "Socio-Cultural: Regional linguistic enclaves. Language: Minority enclaves / Finnish / Swedish.", "Tests the resilience of hyper-digitized Nordic states reliant on subsea interconnects and evaluates non-kinetic response thresholds."),
    ("Cluster 2", "State-Backed Cyber & OT Intrusion Groups", "ICS/OT Network Infiltration: Ransomware and malware activity targeting maritime logistics ports.", "Socio-Cultural: Pluralist institutional networks. Language: Standard English / French / German.", "Disrupts port automation at major channel hubs (Portsmouth/Brest) to slow transatlantic reinforcement logistics during contingencies."),
    ("Cluster 3", "Electromagnetic & Border-Saturation Vectors", "Frontier Sensor & Border Pressure: GNSS jamming, electronic warfare (EW) interference, and irregular border-crossing pressure.", "Socio-Cultural: Cross-border linguistic communities. Language: Russian / Northern Saami / Finnish.", "Degrades northern flank radar and positioning arrays near Garrison Porsanger and complicates multi-national border-control coordination."),
    ("Cluster 4", "Deep-Ocean Subsurface Reconnaissance Vectors", "Deep-Sea Acoustic & Fiber Disruption: Covert tracking, tapping, or severing of fiber runs near Svalbard and IUSS grids.", "Socio-Cultural: High-latitude coastal communities. Language: English / Danish / Greenlandic / Icelandic.", "Degrades real-time early-warning data streams across high-latitude maritime corridors, reducing situational awareness in the GIUK Gap."),
    ("Cluster 5", "Advanced Persistent Threat (APT) Groups", "Terminal CNI Manipulation: Phishing, logic-bomb placement, and persistent IT/OT access vectors at transatlantic ports.", "Socio-Cultural: High-density urban/port networks. Language: US Domestic English / Multilingual Diaspora.", "Disrupts primary staging terminals (Norfolk/Groton) to constrain outbound logistics toward Europe and force an inward defensive posture."),
], columns=["Cluster", "Actor / Vector Category", "Target Vector", "Socio-Linguistic Context", "Operational Assessment / Impact"])

SSEMS_BASES = pd.DataFrame([
    ("Cluster 1", "Greece", "Souda Bay NSA", "NATO Naval Support Activity", "Deep-water berthing, logistics, Eastern Med fleet routing"),
    ("Cluster 1", "Greece", "Larissa Air Base", "Hellenic Air Force / NATO Wings", "Tactical reconnaissance staging, drone/ISR monitoring"),
    ("Cluster 1", "Kosovo / US", "Camp Bondsteel", "US Army Garrison Balkans", "Southern land-corridor stability, transit security"),
    ("Cluster 2", "Sweden", "Visby Garrison", "Gotland Armored Regiment (P 18)", "Central Baltic A2/AD, airspace and maritime vector denial"),
    ("Cluster 2", "Denmark", "Bornholm Node", "Alantiom / Danish Infantry", "Frontline infrastructure defense, sensor/missile warning platform"),
    ("Cluster 2", "United Kingdom", "RNAS Culdrose", "Royal Navy Fleet Air Arm", "English Channel entry monitoring, airborne ASW patrols"),
    ("Cluster 2", "United Kingdom", "HMNB Portsmouth", "Royal Navy Surface Command", "Channel seam defense, surface fleet deployment/strike staging"),
    ("Cluster 2", "France", "Brest Naval Base", "Atlantic Fleet (Force d'Action)", "Western approaches control, nuclear submarine support"),
    ("Cluster 3", "Russia", "Severomorsk Base", "Northern Fleet Headquarters", "Strategic surface command, Arctic signal/radar integration"),
    ("Cluster 3", "Russia", "Gadzhiyevo Base", "24th Submarine Division", "SSBN sanctuary, ballistic missile submarine strike staging"),
    ("Cluster 3", "Russia", "Zaozersk / Vidyayevo", "Northern Fleet Subsurface Forces", "SSN/SSGN forward attack groups, rapid undersea warfare deployments"),
    ("Cluster 3", "Russia", "Okolnaya Bay", "Strategic Weapons Depot", "Submarine missile storage, munitions handling/reloading"),
    ("Cluster 3", "Norway", "Garrison Porsanger", "Finnmark Land Command", "NATO frontier screen, cross-border early warning radar security"),
    ("Cluster 4", "Iceland", "NAS Keflavik", "NATO Maritime Patrol Command", "GIUK Gap chokepoint control, P-8A ASW hunter-killer operations"),
    ("Cluster 4", "Greenland / US", "Pituffik Space Base", "US Space Force (12th SWS)", "Polar early warning phased-array radar, ballistic missile tracking"),
    ("Cluster 4", "Norway", "Olavsvern Base", "Royal Norwegian Naval Command", "Underground/fjord-protected bunker berths for Arctic submarine routing"),
    ("Cluster 4", "Norway", "Coast Guard Sortland", "Outer Coast Guard Command", "High-latitude maritime surveillance, Northern Flank patrol lines"),
    ("Cluster 5", "United States", "Naval Station Norfolk", "US Fleet Forces Command", "Western Atlantic command terminal, reinforcement lane orchestration"),
    ("Cluster 5", "United States", "SUBASE New London", "Atlantic Submarine Force (COMSUBFOR)", "Attack submarine design, training, and deployment for forward deployment"),
    ("Cluster 5", "United States", "USCG Base Boston", "First Coast Guard District", "Domestic maritime defense, Northeast port/CNI protection networks"),
], columns=["Cluster", "Sovereign Host", "Installation Name", "Primary Command Entity", "Strategic Operational Role"])

SSEMS_NUCLEAR = pd.DataFrame([
    ("Cluster 1", "Souda Bay NSA / Marathi Pier (Greece)", "NATO Supercarrier Capability (K14 Berth)", "Support and logistical handling for visiting allied nuclear-powered surface assets (CVNs)."),
    ("Cluster 4", "NAS Keflavik / IUSS Array (Iceland)", "Non-Weapons Base / Sensor Processor", "Data collection hub supporting wide-area subsurface maritime domain awareness."),
    ("Cluster 5", "SUBASE New London Groton (United States)", "Nuclear Propulsion (SSN) Maintenance Yards", "Homeport and maintenance base for the Atlantic Fleet's nuclear-powered fast attack submarines."),
    ("Cluster 3", "Gadzhiyevo Naval Base (Sayda / Olenya Bay)", "Borei-Class SSBN Launch Sanctuary", "Homeport for Delta IV and Borei strategic ballistic missile submarines carrying Bulava SLBMs."),
    ("Cluster 3", "Severomorsk / Guba Okolnaya Depot", "National-Level Active Warhead Storage Facility", "Main munitions and tactical/strategic nuclear warhead checkout and storage bunkers for the Northern Fleet."),
    ("Cluster 3", "Nerpichya Base / Zapadnaya Litsa Fjord", "Heavy Strategic Submarine Berth Facility", "Historical Typhoon-class base; actively maintains deep-water berths for modern multi-role nuclear attack forces."),
    ("Cluster 3", "Andreeva Bay Storage Facility", "Legacy Spent Nuclear Fuel Assemblies (approx. 21,000)", "Subsea reactor fuel element storage and solid/liquid radioactive waste containment site."),
    ("Cluster 3", "Olenya Air Base / Olenegorsk Facility", "Long-Range Aviation Bomb/Cruise Missile Depot", "Staging base for Tu-95MS and Tu-22M3 strategic bombers equipped with nuclear-capable cruise missiles."),
], columns=["Cluster", "Facility Name", "Nuclear Capacity / Profile", "Strategic Operational Function"])

SSEMS_MARITIME_REGIONS = pd.DataFrame([
    ("Cluster 1", "Ocean Space", "Macro Basin", "Mediterranean Sea"),
    ("Cluster 1", "Sea Region", "Sub-Basin", "Ionian Sea / Adriatic Sea / Aegean Sea"),
    ("Cluster 1", "Chokepoint / Seam", "Maritime Strait", "Strait of Otranto; Dardanelles / Bosporus"),
    ("Cluster 2", "Ocean Space", "Macro Basin", "Atlantic Ocean (North Atlantic)"),
    ("Cluster 2", "Sea Region", "Sub-Basin", "Baltic Sea; North Sea"),
    ("Cluster 2", "Micro-Water Body", "Gulf / Channel", "Gulf of Bothnia; Gulf of Finland; Gulf of Riga; Kattegat / Skagerrak; English Channel; The Celtic Sea"),
    ("Cluster 2", "Chokepoint / Seam", "Maritime Strait", "Strait of Dover; Danish Straits (Oresund / Great Belt)"),
    ("Cluster 3", "Ocean Space", "Macro Basin", "Arctic Ocean / North Atlantic Transition"),
    ("Cluster 3", "Sea Region", "Sub-Basin", "Barents Sea; White Sea; Pechora Sea; Varangerfjord; Kola Bay"),
    ("Cluster 3", "Chokepoint / Seam", "Maritime Boundary", "The Bear Island Trough"),
    ("Cluster 4", "Ocean Space", "Macro Basin", "Arctic Ocean; Atlantic Ocean (North Atlantic)"),
    ("Cluster 4", "Sea Region", "Sub-Basin", "Norwegian Sea; Greenland Sea; Labrador Sea; Irminger Sea"),
    ("Cluster 4", "Chokepoint / Seam", "Transoceanic Gap", "GIUK Gap; ACONDA Corridor; Denmark Strait; Davis Strait / Baffin Bay"),
    ("Cluster 5", "Sea Region", "Sub-Basin", "Northwest Atlantic Basin; Gulf of Maine; Chesapeake Bay; Delaware Bay; Long Island Sound"),
    ("Cluster 5", "Chokepoint / Seam", "Port Approaches", "New York Bight / Narrows; Hampton Roads Entrance"),
], columns=["Cluster", "Database Field", "Geographic Classification", "Official / Standard Name"])

SSEMS_LINGUISTICS = pd.DataFrame([
    ("Cluster 1", "Peloponnese / Euboea", "Modern Greek", "Peloponnese Greek / Arvanitika", "Hellenic"),
    ("Cluster 1", "Crete", "Modern Greek", "Cretan Greek", "Hellenic"),
    ("Cluster 1", "Istria Peninsula", "Croatian / Italian", "Istriot / Chakavian", "Romance / South Slavic"),
    ("Cluster 1", "Krk Island", "Croatian", "Insular Chakavian Dialect", "South Slavic"),
    ("Cluster 1", "Dalmatian Coast", "Croatian", "Dalmatian Chakavian", "South Slavic"),
    ("Cluster 2", "Aland Islands", "Swedish", "Aland Swedish", "North Germanic"),
    ("Cluster 2", "Bornholm", "Danish", "Bornholmsk", "North Germanic"),
    ("Cluster 2", "Gotland", "Swedish", "Gutnish (Gutamal)", "North Germanic"),
    ("Cluster 2", "Zealand / Jutland", "Danish", "Jutlandic / Sjaellandsk", "North Germanic"),
    ("Cluster 2", "Fehmarn", "German", "Low German (Plattdeutsch)", "West Germanic"),
    ("Cluster 2", "Channel Islands", "English / French", "Jerriais / Dgernesiaiss", "Romance (Norman)"),
    ("Cluster 3", "Kola Peninsula", "Russian", "Kildin Saami", "Uralic (Finno-Ugric)"),
    ("Cluster 3", "Finnmark / Pasvik", "Norwegian", "Northern Saami / Kven", "Uralic / North Germanic"),
    ("Cluster 3", "Karelian Isthmus", "Russian", "Historical Karelian / Standard Russian", "East Slavic"),
    ("Cluster 4", "Svalbard Enclaves", "Norwegian / Russian", "Polar Norwegian / Mining-Sociolect", "North Germanic / Slavic"),
    ("Cluster 4", "Iceland", "Icelandic", "Homogenous (Harmaeli variant)", "North Germanic"),
    ("Cluster 4", "Faroe Islands", "Faroese / Danish", "Faroese (Foroskt)", "North Germanic"),
    ("Cluster 4", "Greenland (West & East/Thule)", "Greenlandic", "Kalaallisut; Tunumiisut / Inuktun", "Eskimo-Aleut"),
    ("Cluster 5", "Long Island", "English", "New York Metropolitan English", "West Germanic"),
    ("Cluster 5", "Delmarva Peninsula", "English", "Delaware Valley / Chesapeake Mid-Atlantic", "West Germanic"),
    ("Cluster 5", "Outer Banks", "English", "Hoi Toider (Ocracoke Brogue)", "West Germanic"),
], columns=["Cluster", "Strategic Node", "Official Language", "Regional / Insular Dialect", "Linguistic Group"])

# Canonical Ontology Projection Registry (Raw files stay unchanged on disk)
RAW_TO_ONTOLOGY = {
    "submarine_cables.csv": {"Domain": "Maritime", "Node Class": "Maritime Nodes", "Infrastructure Class": "Maritime Infrastructure", "Dependency Class": "Maritime Dependencies", "Warfighting Function Class": "Protection"},
    "cable_landing_points.csv": {"Domain": "Maritime", "Node Class": "Maritime Nodes", "Infrastructure Class": "Maritime Infrastructure", "Dependency Class": "Maritime Dependencies", "Warfighting Function Class": "Sustainment"},
    "baltic_cables_bsh.csv": {"Domain": "Maritime", "Node Class": "Maritime Nodes", "Infrastructure Class": "Maritime Infrastructure", "Dependency Class": "Maritime Dependencies", "Warfighting Function Class": "Protection"},
    "ais_corridor_summary.csv": {"Domain": "Maritime", "Node Class": "Maritime Nodes", "Infrastructure Class": "Maritime Infrastructure", "Dependency Class": "Maritime Dependencies", "Warfighting Function Class": "Maneuver"},
    "ais_grid_01deg_pivoted.csv": {"Domain": "Maritime", "Node Class": "Maritime Nodes", "Infrastructure Class": "Maritime Infrastructure", "Dependency Class": "Maritime Dependencies", "Warfighting Function Class": "Maneuver"},
    "aviation_tracks.csv": {"Domain": "Air", "Node Class": "Air Nodes", "Infrastructure Class": "Air Infrastructure", "Dependency Class": "Air Dependencies", "Warfighting Function Class": "Maneuver"},
    "drone_incursions_2026.csv": {"Domain": "Air", "Node Class": "Air Nodes", "Infrastructure Class": "Air Infrastructure", "Dependency Class": "Air Dependencies", "Warfighting Function Class": "Intelligence"},
    "gnss_constellations.csv": {"Domain": "Space", "Node Class": "Space Nodes", "Infrastructure Class": "Space Infrastructure", "Dependency Class": "Space Dependencies", "Warfighting Function Class": "Command and Control"},
    "active_satellites.csv": {"Domain": "Space", "Node Class": "Space Nodes", "Infrastructure Class": "Space Infrastructure", "Dependency Class": "Space Dependencies", "Warfighting Function Class": "Intelligence"},
    "cyber_incidents_eurepoc.csv": {"Domain": "Cyber", "Node Class": "Cyber Nodes", "Infrastructure Class": "Cyber Infrastructure", "Dependency Class": "Cyber Dependencies", "Warfighting Function Class": "Fires"},
    "cisa_kev.csv": {"Domain": "Cyber", "Node Class": "Cyber Nodes", "Infrastructure Class": "Cyber Infrastructure", "Dependency Class": "Cyber Dependencies", "Warfighting Function Class": "Protection"},
    "disinformation.csv": {"Domain": "Information", "Node Class": "Information Nodes", "Infrastructure Class": "Information Infrastructure", "Dependency Class": "Information Dependencies", "Warfighting Function Class": "Information"},
    "energy_dayahead_prices.csv": {"Domain": "Civil Infrastructure", "Node Class": "Civil-Infrastructure Nodes", "Infrastructure Class": "Civil Infrastructure", "Dependency Class": "Civil-Infrastructure Dependencies", "Warfighting Function Class": "Sustainment"},
    "governance.csv": {"Domain": "Political", "Node Class": "Political Nodes", "Infrastructure Class": "Governance Infrastructure", "Dependency Class": "Political Dependencies", "Warfighting Function Class": "Command and Control"},
    "gdp.csv": {"Domain": "Economic", "Node Class": "Economic Nodes", "Infrastructure Class": "Economic Infrastructure", "Dependency Class": "Economic Dependencies", "Warfighting Function Class": "Sustainment"},
}

THEATER_TO_CORRIDOR = {
    "T-BA": "Baltic Sea Corridor",
    "T-BN": "North Sea Corridor",
    "T-GI": "GIUK Gap",
}


def _round_half_up(val: float) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def render_chart(fig: go.Figure, map_chart: bool = False) -> None:
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Arial, sans-serif", size=12, color="#263445"),
        title=dict(font=dict(size=15), x=0.01, xanchor="left", y=0.97, yanchor="top"),
        margin=dict(l=20, r=80 if map_chart else 20, t=64, b=76 if map_chart else 44),
    )
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


def build_tile_map(
    traces: list[dict],
    center_lat: float,
    center_lon: float,
    zoom: float,
    map_style: str,
    title: str,
    height: int = 540,
) -> go.Figure:
    fig = go.Figure()
    use_new = hasattr(go, "Scattermap")
    TraceCls = go.Scattermap if use_new else go.Scattermapbox
    for tr in traces:
        fig.add_trace(
            TraceCls(
                lat=tr["lat"],
                lon=tr["lon"],
                mode="markers",
                name=tr["name"],
                showlegend=tr.get("showlegend", True),
                text=tr.get("text"),
                hoverinfo="text",
                marker=tr["marker"],
            )
        )
    layout_key = "map" if use_new else "mapbox"
    fig.update_layout(
        title=title,
        height=height,
        legend=dict(orientation="h", yanchor="top", y=-0.04, xanchor="left", x=0.0),
        **{
            layout_key: dict(
                style=map_style,
                center=dict(lat=center_lat, lon=center_lon),
                zoom=zoom,
            )
        },
    )
    return fig


@st.cache_data(show_spinner=False)
def load_sheet(data_dir: str, filename: str, sheet_name: str | int = 0) -> pd.DataFrame:
    base_dir = Path(data_dir)
    app_dir = Path(__file__).resolve().parent
    candidates = [
        base_dir / filename,
        base_dir / "workbooks" / filename,
        base_dir / "data" / filename,
        app_dir / filename,
        app_dir / "workbooks" / filename,
        app_dir / "data" / filename,
    ]
    for path in candidates:
        if path.exists():
            try:
                return pd.read_excel(path, sheet_name=sheet_name)
            except Exception:
                pass
    return pd.DataFrame()


@st.cache_data(show_spinner=False)
def load_csv_raw(data_dir: str, filename: str, subfolder: str = "") -> pd.DataFrame:
    base_dir = Path(data_dir)
    app_dir = Path(__file__).resolve().parent
    candidates = [
        base_dir / subfolder / filename if subfolder else base_dir / filename,
        base_dir / filename,
        app_dir / subfolder / filename if subfolder else app_dir / filename,
        app_dir / filename,
    ]
    for p in candidates:
        if p.exists():
            try:
                return pd.read_csv(p, encoding="utf-8-sig", low_memory=False)
            except Exception:
                pass
    return pd.DataFrame()


def load_raw_with_workbook_fallback(data_dir: str, csv_name: str, wb_sheet: str) -> pd.DataFrame:
    df = load_csv_raw(data_dir, csv_name, subfolder="telemetry")
    if not df.empty:
        return df
    df = load_sheet(data_dir, "telemetry_combined.xlsx", wb_sheet)
    if not df.empty:
        return df
    return load_sheet(data_dir, "telemetry.xlsx", wb_sheet)


@st.cache_data(show_spinner=False)
def load_audit_tables(data_dir: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    base_cce = load_sheet(data_dir, "baseline.xlsx", "cce")
    base_sh = load_sheet(data_dir, "baseline.xlsx", "sh")
    cyber_mm = load_sheet(data_dir, "baseline.xlsx", "mm")
    hist_cce = base_cce.iloc[:16].copy() if len(base_cce) >= 37 else pd.DataFrame()
    cyber_cce = base_cce.iloc[16:].copy() if len(base_cce) >= 37 else pd.DataFrame()
    hist_sh = base_sh.iloc[:12].copy() if len(base_sh) >= 33 else pd.DataFrame()
    cyber_sh = base_sh.iloc[12:].copy() if len(base_sh) >= 33 else pd.DataFrame()
    return hist_cce, cyber_cce, hist_sh, cyber_sh, cyber_mm



@st.cache_data(show_spinner=False)
def build_gnss_signature_and_dispersion_fig() -> go.Figure:
    rng = np.random.default_rng(42)
    freq = np.linspace(1560, 1610, 800)
    noise = -112.0 + rng.normal(0, 1.8, len(freq))
    wideband = -112.0 + 43.0 * np.exp(-0.5 * ((freq - 1587.5) / 14.0) ** 2) + rng.normal(0, 1.8, len(freq))
    tones = np.zeros_like(freq)
    for center in [1571.0, 1575.42, 1580.2, 1592.5, 1602.0]:
        tones += 46.0 * np.exp(-0.5 * ((freq - center) / 0.28) ** 2)
    multitone = -112.0 + tones + rng.normal(0, 1.8, len(freq))

    fig = make_subplots(
        rows=3, cols=2,
        column_widths=[0.58, 0.42],
        specs=[[{}, {"rowspan": 3}], [{}, None], [{}, None]],
        subplot_titles=("Interference Signatures (frequency domain)", "Position Fix Dispersion", "", "", ""),
        vertical_spacing=0.08,
        horizontal_spacing=0.08,
    )

    fig.add_trace(go.Scatter(x=freq, y=noise, mode="lines", line=dict(color="#4A90D9", width=1.4), fill="tozeroy", fillcolor="rgba(74,144,217,0.18)", name="Nominal (no interference)", showlegend=False), row=1, col=1)
    fig.add_trace(go.Scatter(x=freq, y=wideband, mode="lines", line=dict(color="#0B2D48", width=1.4), fill="tozeroy", fillcolor="rgba(11,45,72,0.18)", name="Multi-constellation jamming", showlegend=False), row=2, col=1)
    fig.add_trace(go.Scatter(x=freq, y=multitone, mode="lines", line=dict(color="#C8102E", width=1.4), fill="tozeroy", fillcolor="rgba(200,16,46,0.18)", name="Multi-tone interference", showlegend=False), row=3, col=1)

    for r_idx, lbl, col in [(1, "Nominal (no interference)", "#4A90D9"), (2, "Multi-constellation jamming (summer)", "#0B2D48"), (3, "Multi-tone interference (later in year)", "#C8102E")]:
        fig.add_annotation(x=1561, y=-68, text=f"<b>{lbl}</b>", showarrow=False, xanchor="left", font=dict(color=col, size=11), row=r_idx, col=1)
        fig.add_vline(x=1575.42, line_dash="dot", line_color="#7A8B99", line_width=1, row=r_idx, col=1)
        fig.add_vline(x=1602.0, line_dash="dot", line_color="#7A8B99", line_width=1, row=r_idx, col=1)
        fig.update_yaxes(range=[-125, -55], tickvals=[-120, -90, -60], row=r_idx, col=1)

    fig.update_yaxes(title_text="Received power (dBm)", row=2, col=1)
    fig.update_xaxes(title_text="Frequency (MHz)", row=3, col=1)

    # Right panel: Position Fix Dispersion
    sev_x = rng.normal(0, 18.5, 320)
    sev_y = rng.normal(0, 18.5, 320)
    nom_x = rng.normal(0, 2.1, 80)
    nom_y = rng.normal(0, 2.1, 80)
    fig.add_trace(go.Scatter(x=sev_x, y=sev_y, mode="markers", marker=dict(color="#C8102E", size=5, opacity=0.55), name="Severe interference (>35 m)"), row=1, col=2)
    fig.add_trace(go.Scatter(x=nom_x, y=nom_y, mode="markers", marker=dict(color="#4A90D9", size=6, opacity=0.85), name="Nominal (3-5 m)"), row=1, col=2)

    theta = np.linspace(0, 2 * np.pi, 180)
    fig.add_trace(go.Scatter(x=35 * np.cos(theta), y=35 * np.sin(theta), mode="lines", line=dict(color="#0B2D48", dash="dash", width=1.6), showlegend=False), row=1, col=2)
    fig.add_trace(go.Scatter(x=5 * np.cos(theta), y=5 * np.sin(theta), mode="lines", line=dict(color="#0B2D48", width=1.5), showlegend=False), row=1, col=2)
    fig.add_annotation(x=0, y=38, text="35 m", showarrow=False, font=dict(color="#0B2D48", size=11), row=1, col=2)
    fig.add_annotation(x=0, y=8, text="5 m", showarrow=False, font=dict(color="#0B2D48", size=11), row=1, col=2)
    fig.update_xaxes(title_text="East offset (m)", range=[-65, 65], row=1, col=2)
    fig.update_yaxes(title_text="North offset (m)", range=[-65, 65], scaleanchor="x2", scaleratio=1, row=1, col=2)

    fig.update_layout(height=540, title="Baltic Sea GNSS Interference Profile (Illustrative Signature)", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0))
    return fig



@st.cache_data(show_spinner=False)
def classify_and_compute_orbits(sat_df: pd.DataFrame) -> pd.DataFrame:
    if sat_df.empty or not {"mean_motion", "eccentricity", "inclination"}.issubset(sat_df.columns):
        return pd.DataFrame()
    df = sat_df.dropna(subset=["mean_motion", "eccentricity", "inclination"]).copy()
    df = df[df["mean_motion"] > 0].copy()
    mu = 398600.4418
    n_rad_s = df["mean_motion"] * (2.0 * np.pi / 86400.0)
    a_km = (mu / (n_rad_s ** 2)) ** (1.0 / 3.0)
    df["alt_km"] = a_km - 6371.0

    def regime(row):
        if row["eccentricity"] >= 0.25 or row["alt_km"] > 36500:
            return "HEO"
        if 35000 <= row["alt_km"] <= 36500:
            return "GEO" if row["inclination"] < 5.0 else "GSO"
        if row["alt_km"] >= 2000:
            return "MEO"
        return "LEO"

    df["Regime"] = df.apply(regime, axis=1)
    # Distinct radial bands in Earth-radii so LEO, MEO, GEO/GSO, and HEO shells are clearly separated
    def band_radius(row):
        reg = row["Regime"]
        alt = row["alt_km"]
        if reg == "LEO":
            return 1.68 + 0.22 * np.clip((alt - 160.0) / 1840.0, 0.0, 1.0)
        if reg == "MEO":
            return 2.15 + 0.25 * np.clip((alt - 2000.0) / 33000.0, 0.0, 1.0)
        if reg in ("GEO", "GSO"):
            return 2.75 + 0.08 * np.clip((alt - 35000.0) / 1500.0, 0.0, 1.0)
        return 3.15 + 0.45 * np.clip(row["eccentricity"], 0.0, 0.9)

    r_vis = df.apply(band_radius, axis=1).values
    inc = np.radians(df["inclination"])
    raan = np.radians(df["ra_of_asc_node"].fillna(0.0))
    argp = np.radians(df["arg_of_pericenter"].fillna(0.0))
    ma = np.radians(df["mean_anomaly"].fillna(0.0))
    u = argp + ma

    df["x"] = r_vis * (np.cos(raan) * np.cos(u) - np.sin(raan) * np.sin(u) * np.cos(inc))
    df["y"] = r_vis * (np.sin(raan) * np.cos(u) + np.cos(raan) * np.sin(u) * np.cos(inc))
    df["z"] = r_vis * (np.sin(u) * np.sin(inc))
    return df



def load_earth_surface_texture(data_dir: str) -> tuple[np.ndarray, list] | tuple[None, None]:
    from PIL import Image
    names = ["earth_bluemarble.jpg", "earth_bluemarble.png", "earth_texture.jpg", "earth_texture.png"]
    for base in [Path(data_dir), Path(__file__).resolve().parent]:
        for name in names:
            p = base / name
            if p.exists():
                try:
                    img = Image.open(p).convert("RGB").resize((360, 180))
                    # Row 0 is North Pole (phi=0 -> z=+1), so do NOT flip vertically
                    q = img.quantize(colors=64, method=Image.Quantize.MEDIANCUT)
                    pal = q.getpalette()[: 64 * 3]
                    rgb_list = [(pal[3 * i], pal[3 * i + 1], pal[3 * i + 2]) for i in range(64)]
                    # Sort palette by (luminance + green-blue balance) so interpolation never jumps across unrelated hues
                    order = sorted(range(64), key=lambda i: (rgb_list[i][0] + rgb_list[i][1] - rgb_list[i][2], sum(rgb_list[i])))
                    inv_order = [0] * 64
                    for new_idx, old_idx in enumerate(order):
                        inv_order[old_idx] = new_idx
                    cscale = [[new_i / 63.0, f"rgb({rgb_list[old_i][0]},{rgb_list[old_i][1]},{rgb_list[old_i][2]})"] for new_i, old_i in enumerate(order)]
                    idx_arr = np.vectorize(lambda x: inv_order[x])(np.array(q, dtype=int))
                    scolor = idx_arr.T.astype(float) / 63.0
                    return scolor, cscale
                except Exception:
                    pass
    return None, None


def build_space_orbit_3d_fig(sat_df: pd.DataFrame, gnss_df: pd.DataFrame, data_dir: str) -> tuple[go.Figure, pd.DataFrame]:
    orb = classify_and_compute_orbits(sat_df)
    gnss_orb = classify_and_compute_orbits(gnss_df)
    regime_counts = orb["Regime"].value_counts().reset_index() if not orb.empty else pd.DataFrame(columns=["Regime", "Objects"])
    if not regime_counts.empty:
        regime_counts.columns = ["Regime", "Objects"]

    fig = go.Figure()

    # Starry deep-space backdrop
    rng = np.random.default_rng(101)
    s_phi = np.arccos(rng.uniform(-1, 1, 700))
    s_theta = rng.uniform(0, 2 * np.pi, 700)
    s_r = rng.uniform(4.2, 6.2, 700)
    fig.add_trace(go.Scatter3d(
        x=s_r * np.sin(s_phi) * np.cos(s_theta),
        y=s_r * np.sin(s_phi) * np.sin(s_theta),
        z=s_r * np.cos(s_phi),
        mode="markers",
        marker=dict(size=1.2, color="#CBD5E1", opacity=0.45),
        showlegend=False,
        hoverinfo="skip",
    ))

    # 3D Earth sphere (radius = 1.0) with subtle ocean/atmosphere shading
    phi = np.linspace(0, np.pi, 36)
    theta = np.linspace(0, 2 * np.pi, 54)
    PHI, THETA = np.meshgrid(phi, theta)
    xe = np.sin(PHI) * np.cos(THETA)
    ye = np.sin(PHI) * np.sin(THETA)
    ze = np.cos(PHI)
    scolor, cscale = load_earth_surface_texture(data_dir)
    if scolor is not None and cscale is not None:
        phi_t = np.linspace(0, np.pi, scolor.shape[1])
        theta_t = np.linspace(0, 2 * np.pi, scolor.shape[0])
        PHI_T, THETA_T = np.meshgrid(phi_t, theta_t)
        fig.add_trace(go.Surface(
            x=np.sin(PHI_T) * np.cos(THETA_T),
            y=np.sin(PHI_T) * np.sin(THETA_T),
            z=np.cos(PHI_T),
            surfacecolor=scolor,
            colorscale=cscale,
            cmin=0.0, cmax=1.0,
            showscale=False, opacity=0.98, lighting=dict(ambient=0.9, diffuse=0.8), hoverinfo="skip", name="Earth",
        ))
    else:
        fig.add_trace(go.Surface(
            x=xe, y=ye, z=ze,
            colorscale=[[0.0, "#071E3D"], [0.5, "#0D3B66"], [1.0, "#1D6FA5"]],
            showscale=False, opacity=0.96, hoverinfo="skip", name="Earth",
        ))

    ang = np.linspace(0, 2 * np.pi, 140)

    colors = {"LEO": "#00E676", "MEO": "#FF40FF", "GEO": "#00E5FF", "GSO": "#B388FF", "HEO": "#FF5252"}

    # Plot ALL ~16,873 active satellites in their real Keplerian 3D orbital shells
    if not orb.empty:
        for reg, col in colors.items():
            sub = orb[orb["Regime"] == reg]
            if sub.empty:
                continue
            fig.add_trace(go.Scatter3d(
                x=sub["x"], y=sub["y"], z=sub["z"],
                mode="markers",
                name=f"{reg} ({len(sub):,})",
                marker=dict(size=0.9 if reg == "LEO" else 2.6, color=col, opacity=0.22 if reg == "LEO" else 0.9),
                text=[f"<b>{r['object_name']}</b><br>Regime: {r['Regime']}<br>Alt: {r['alt_km']:,.0f} km<br>Inc: {r['inclination']:.1f}° | Ecc: {r['eccentricity']:.3f}" for _, r in sub.iterrows()],
                hoverinfo="text",
            ))

    # Highlight all 171 GNSS Constellation satellites
    if not gnss_orb.empty:
        fig.add_trace(go.Scatter3d(
            x=gnss_orb["x"], y=gnss_orb["y"], z=gnss_orb["z"],
            mode="markers",
            name=f"GNSS ({len(gnss_orb):,})",
            marker=dict(size=3.6, color="#FFD600", symbol="diamond", opacity=0.95),
            text=[f"<b>{r['object_name']}</b> (GNSS)<br>Alt: {r['alt_km']:,.0f} km | Inc: {r['inclination']:.1f}°" for _, r in gnss_orb.iterrows()],
            hoverinfo="text",
        ))

    # Dashed orbital regime rings + 3D labels matching reference style
    ring_specs = [
        ("LEO", 1.78, 28.0, (1.82, 0.0, 0.30)),
        ("MEO", 2.25, 55.0, (0.0, 1.75, 1.65)),
        ("GEO", 2.78, 0.0, (2.85, 0.3, 0.12)),
        ("GSO", 2.80, 45.0, (-2.00, 1.48, 1.48)),
    ]
    for reg, r_val, inc_deg, lbl_pos in ring_specs:
        inc_r = np.radians(inc_deg)
        fig.add_trace(go.Scatter3d(
            x=r_val * np.cos(ang),
            y=r_val * np.sin(ang) * np.cos(inc_r),
            z=r_val * np.sin(ang) * np.sin(inc_r),
            mode="lines", line=dict(color=colors[reg], width=2.8, dash="dash"),
            showlegend=False, hoverinfo="skip",
        ))
        fig.add_trace(go.Scatter3d(
            x=[lbl_pos[0]], y=[lbl_pos[1]], z=[lbl_pos[2]],
            mode="text", text=[f"<b>{reg}</b>"],
            textfont=dict(color=colors[reg], size=13),
            showlegend=False, hoverinfo="skip",
        ))

    heo_a, heo_e, heo_inc = 2.65, 0.55, np.radians(63.4)
    r_heo = heo_a * (1 - heo_e ** 2) / (1 + heo_e * np.cos(ang))
    fig.add_trace(go.Scatter3d(
        x=r_heo * np.cos(ang),
        y=r_heo * np.sin(ang) * np.cos(heo_inc),
        z=r_heo * np.sin(ang) * np.sin(heo_inc),
        mode="lines", line=dict(color=colors["HEO"], width=2.8, dash="dash"),
        showlegend=False, hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter3d(
        x=[-2.2], y=[1.8], z=[2.3],
        mode="text", text=["<b>HEO</b>"],
        textfont=dict(color=colors["HEO"], size=13),
        showlegend=False, hoverinfo="skip",
    ))

    fig.update_layout(
        template="plotly_dark",
        title=dict(text="Space Domain: All Active Satellites & GNSS Constellations (3D Orbital Regimes)", font=dict(color="#F0F4F8", size=15), x=0.02, y=0.96),
        height=600,
        paper_bgcolor="#040710",
        font=dict(color="#F0F4F8"),
        scene=dict(
            bgcolor="#040710",
            xaxis=dict(visible=False, range=[-3.6, 3.6]),
            yaxis=dict(visible=False, range=[-3.6, 3.6]),
            zaxis=dict(visible=False, range=[-3.6, 3.6]),
            aspectmode="cube",
            camera=dict(eye=dict(x=1.05, y=1.05, z=0.58)),
        ),
        legend=dict(orientation="h", yanchor="bottom", y=0.01, xanchor="left", x=0.01, bgcolor="rgba(4,7,16,0.75)", font=dict(color="#F0F4F8", size=12)),
        margin=dict(l=0, r=0, t=60, b=10),
    )
    return fig, regime_counts


@st.cache_data(show_spinner=False)
def build_gnss_spectrogram_fig() -> go.Figure:
    rng = np.random.default_rng(7)
    t_hrs = np.linspace(0, 24, 240)
    freqs = np.linspace(1560, 1610, 100)
    T, F = np.meshgrid(t_hrs, freqs)

    power = -110.0 + rng.normal(0, 1.5, T.shape)
    wb_env = np.exp(-0.5 * ((T - 6.7) / 1.4) ** 2) * (0.85 + 0.15 * np.cos(2 * np.pi * (T - 6.7) / 1.3))
    power += 48.0 * wb_env * np.exp(-0.5 * ((F - 1586.0) / 13.0) ** 2)

    for b_start, b_end in [(14.0, 15.6), (16.4, 18.0), (18.8, 21.2)]:
        b_mask = (T >= b_start) & (T <= b_end)
        for center in [1571.0, 1575.42, 1580.2, 1592.5, 1602.0]:
            power += 50.0 * b_mask * np.exp(-0.5 * ((F - center) / 0.55) ** 2)

    peak_inband = power.max(axis=0)
    fig = make_subplots(rows=2, cols=1, row_heights=[0.72, 0.28], shared_xaxes=True, vertical_spacing=0.08)
    fig.add_trace(
        go.Heatmap(x=t_hrs, y=freqs, z=power, colorscale=[[0.0, "#041628"], [0.4, "#0B3C6D"], [0.75, "#4A90D9"], [1.0, "#F5F9FC"]], zmin=-118, zmax=-58, colorbar=dict(title="Received power (dBm)")),
        row=1, col=1,
    )
    fig.add_hline(y=1575.42, line_dash="dot", line_color="#FFFFFF", line_width=1, row=1, col=1)
    fig.add_hline(y=1602.0, line_dash="dot", line_color="#FFFFFF", line_width=1, row=1, col=1)
    fig.add_trace(go.Scatter(x=t_hrs, y=peak_inband, mode="lines", line=dict(color="#0B2D48", width=1.6), fill="tozeroy", fillcolor="rgba(200,16,46,0.28)", name="Peak in-band power"), row=2, col=1)
    fig.add_hline(y=-95, line_dash="dash", line_color="#C8102E", line_width=1.5, row=2, col=1)
    fig.update_yaxes(title_text="Frequency (MHz)", row=1, col=1)
    fig.update_yaxes(title_text="Peak (dBm)", range=[-120, -50], row=2, col=1)
    fig.update_xaxes(title_text="Observation time (hours)", row=2, col=1)
    fig.update_layout(height=480, title="Baltic GNSS Interference Spectrogram (Illustrative 24h Signature)", showlegend=False)
    return fig


@st.cache_data(show_spinner=False)
def build_spoofing_takeover_fig() -> go.Figure:
    rng = np.random.default_rng(19)
    t = np.linspace(0, 12, 300)
    sigmoid = 1.0 / (1.0 + np.exp(-(t - 5.2) / 0.45))
    false_pos = 3.0 + 183.0 * sigmoid + rng.normal(0, 3.2, len(t))
    residual = 4.0 + 42.0 * sigmoid + rng.normal(0, 1.4, len(t))

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08)
    fig.add_trace(go.Scatter(x=t, y=false_pos, mode="lines", line=dict(color="#0072B2", width=2.2), name="False-position offset"), row=1, col=1)
    fig.add_trace(go.Scatter(x=t, y=residual, mode="lines", line=dict(color="#D55E00", width=2.2), name="Receiver residual"), row=2, col=1)
    fig.add_vline(x=5.2, line_dash="dash", line_color="#222222", line_width=1.3, row=1, col=1)
    fig.add_vline(x=5.2, line_dash="dash", line_color="#222222", line_width=1.3, row=2, col=1)
    fig.add_hline(y=15.0, line_dash="dash", line_color="#222222", line_width=1.2, row=2, col=1)
    fig.update_yaxes(title_text="False-position offset (m)", row=1, col=1)
    fig.update_yaxes(title_text="Receiver residual (m)", row=2, col=1)
    fig.update_xaxes(title_text="Scenario time (min)", row=2, col=1)
    fig.update_layout(height=420, title="GNSS Spoofing False-Position and Residual Time Series (Illustrative Takeover)", showlegend=False)
    return fig


def main() -> None:
    st.title("The AmberGhost Dashboard")
    st.caption(
        'The name AmberGhost reflects the thermostatic threshold between Boiling and Critical states—an '
        'amber-like cascade before systemic rupture—paired with "the ghost signal," capturing the subtle, '
        'deniable gray-zone activity that drives escalation beneath overt thresholds.'
    )

    with st.sidebar:
        st.header("Dashboard Controls")
        with st.expander("Data Source Paths", expanded=False):
            data_dir = st.text_input("Workbook & CSV folder", value=str(DEFAULT_DATA_DIR))
            report_path = st.text_input("Findings brief (.md)", value=str(DEFAULT_REPORT_PATH))
        st.divider()
        st.header("SSEMS Cluster Filter")
        sel_cluster = st.selectbox(
            "Governing SSEMS Cluster",
            ["All Clusters"] + list(SSEMS_CLUSTERS.keys()),
            format_func=lambda k: SSEMS_CLUSTERS.get(k, k),
        )
        st.divider()
        st.header("Map Appearance")
        map_style = st.selectbox(
            "Basemap",
            ["carto-positron", "carto-darkmatter", "open-street-map"],
            index=0,
        )

    # 1. Official Ontology CSVs
    ont_matrix = load_csv_raw(data_dir, "ontology.csv", "ontology")
    if ont_matrix.empty:
        ont_matrix = load_sheet(data_dir, "eo.xlsx", "eo")
    ont_corridors = load_csv_raw(data_dir, "corridors.csv", "ontology")
    if ont_corridors.empty:
        ont_corridors = load_sheet(data_dir, "eo.xlsx", "corridors")
    ont_domains = load_csv_raw(data_dir, "domains.csv", "ontology")
    ont_nodes = load_csv_raw(data_dir, "nodes.csv", "ontology")
    ont_infra = load_csv_raw(data_dir, "Infrastructure.csv", "ontology")
    ont_dep = load_csv_raw(data_dir, "dependency.csv", "ontology")
    ont_actor = load_csv_raw(data_dir, "actor.csv", "ontology")
    ont_edges = load_csv_raw(data_dir, "edges.csv", "ontology")
    ont_atlases = load_csv_raw(data_dir, "atlases.csv", "ontology")
    ont_wf = load_csv_raw(data_dir, "wrfighting.csv", "ontology")
    ont_cap = load_csv_raw(data_dir, "capability.csv", "ontology")

    # 2. Enriched Node Master & Assessment Workbooks (prefer amber_ghost_unique.xlsx)
    ag = load_sheet(data_dir, "amber_ghost_unique.xlsx", "Phase_Masters_Unique")
    if ag.empty:
        ag = load_sheet(data_dir, "amberghost.xlsx", "Phase_Masters_Unique")
    vk_inc = load_sheet(data_dir, "vk.xlsx", "INCIDENTS_MASTER")
    if vk_inc.empty:
        vk_inc = load_raw_with_workbook_fallback(data_dir, "infra_incidents.csv", "Infra_Incidents")
    isel_summary = load_sheet(data_dir, "isel.xlsx", "Country_Summary")
    isel_obs = load_sheet(data_dir, "isel.xlsx", "ISEL_Observations")
    lac_df = load_sheet(data_dir, "lac.xlsx", "Country_Year_LAC")
    vk_flags = load_sheet(data_dir, "vk.xlsx", "VK_INCLUSION_FLAGS")
    vk_models = load_sheet(data_dir, "vk.xlsx", "VK_DOMAIN_MODELS")
    uess_blk = load_sheet(data_dir, "uess.xlsx", "Level5_Block_Audit")
    gfc_inc = load_sheet(data_dir, "gfc.xlsx", "INCIDENTS_MASTER")
    hist_cce, cyber_cce, hist_sh, cyber_sh, cyber_mm = load_audit_tables(data_dir)

    # 3. Raw Telemetry CSVs (unchanged on disk, workbook fallback)
    raw_datasets = {
        "submarine_cables.csv": load_raw_with_workbook_fallback(data_dir, "submarine_cables.csv", "Submarine_Cables"),
        "cable_landing_points.csv": load_raw_with_workbook_fallback(data_dir, "cable_landing_points.csv", "Cable_Landing_Points"),
        "baltic_cables_bsh.csv": load_raw_with_workbook_fallback(data_dir, "baltic_cables_bsh.csv", "Baltic_Cables_BSH"),
        "ais_corridor_summary.csv": load_raw_with_workbook_fallback(data_dir, "ais_corridor_summary.csv", "AIS_Corridor_Summary"),
        "ais_grid_01deg_pivoted.csv": load_raw_with_workbook_fallback(data_dir, "ais_grid_01deg_pivoted.csv", "AIS_Grid_01deg_Pivoted"),
        "aviation_tracks.csv": load_raw_with_workbook_fallback(data_dir, "aviation_tracks.csv", "ADSB_Flight_Tracks"),
        "drone_incursions_2026.csv": load_raw_with_workbook_fallback(data_dir, "drone_incursions_2026.csv", "Drone_Incursions_2026"),
        "gnss_constellations.csv": load_raw_with_workbook_fallback(data_dir, "gnss_constellations.csv", "GNSS_Constellations"),
        "active_satellites.csv": load_raw_with_workbook_fallback(data_dir, "active_satellites.csv", "Active_Satellites"),
        "cyber_incidents_eurepoc.csv": load_raw_with_workbook_fallback(data_dir, "cyber_incidents_eurepoc.csv", "Cyber_Incidents_EuRepoC"),
        "cisa_kev.csv": load_raw_with_workbook_fallback(data_dir, "cisa_kev.csv", "CISA_KEV"),
        "disinformation.csv": load_raw_with_workbook_fallback(data_dir, "disinformation.csv", "Disinfo_Claims"),
        "energy_dayahead_prices.csv": load_raw_with_workbook_fallback(data_dir, "energy_dayahead_prices.csv", "Energy_DayAhead_Prices"),
        "governance.csv": load_raw_with_workbook_fallback(data_dir, "governance.csv", "Governance"),
        "gdp.csv": load_raw_with_workbook_fallback(data_dir, "gdp.csv", "GDP"),
    }
    inc_master = load_raw_with_workbook_fallback(data_dir, "incident_master_corridor.csv", "Incident_Master_Corridor")
    subsea_inc = load_sheet(data_dir, "telemetry_combined.xlsx", "Corridor_Subsea_Incidents")
    if subsea_inc.empty:
        subsea_inc = load_sheet(data_dir, "telemetry.xlsx", "Corridor_Subsea_Incidents")
    gnss_monthly = load_sheet(data_dir, "telemetry_combined.xlsx", "GNSS_H3_Monthly")
    if gnss_monthly.empty:
        gnss_monthly = load_sheet(data_dir, "telemetry.xlsx", "GNSS_H3_Monthly")
    gnss_events = load_sheet(data_dir, "telemetry_combined.xlsx", "GNSS_Degradation_Events")
    if gnss_events.empty:
        gnss_events = load_sheet(data_dir, "telemetry.xlsx", "GNSS_Degradation_Events")
    offshore_wind = load_sheet(data_dir, "telemetry_combined.xlsx", "Offshore_Wind")
    if offshore_wind.empty:
        offshore_wind = load_sheet(data_dir, "telemetry.xlsx", "Offshore_Wind")

    # Filter SSEMS ledgers by selected cluster
    def filter_cluster(df: pd.DataFrame) -> pd.DataFrame:
        if sel_cluster == "All Clusters":
            return df
        return df[df["Cluster"] == sel_cluster]

    ssems_nodes_f = filter_cluster(SSEMS_SPATIAL_NODES)
    ssems_camp_f = filter_cluster(SSEMS_CAMPAIGNS)
    ssems_threat_f = filter_cluster(SSEMS_THREATS)
    ssems_base_f = filter_cluster(SSEMS_BASES)
    ssems_nuc_f = filter_cluster(SSEMS_NUCLEAR)
    ssems_mar_f = filter_cluster(SSEMS_MARITIME_REGIONS)
    ssems_ling_f = filter_cluster(SSEMS_LINGUISTICS)

    # Ontology Coverage Ledger (Zero raw filenames exposed)
    ont_ledger_rows = []
    for fname, meta in RAW_TO_ONTOLOGY.items():
        ont_ledger_rows.append(
            {
                "Operational Domain": meta["Domain"],
                "Node Class": meta["Node Class"],
                "Infrastructure Class": meta["Infrastructure Class"],
                "Dependency Class": meta["Dependency Class"],
                "Warfighting Function": meta["Warfighting Function Class"],
                "Ingested Records": len(raw_datasets[fname]),
            }
        )
    if not inc_master.empty:
        for raw_dom, grp in inc_master.groupby("domain"):
            canon_dom = "Air" if str(raw_dom) == "Air/Hybrid" else str(raw_dom)
            ont_ledger_rows.append(
                {
                    "Operational Domain": canon_dom,
                    "Node Class": f"{canon_dom} Nodes",
                    "Infrastructure Class": f"{canon_dom} Infrastructure",
                    "Dependency Class": f"{canon_dom} Dependencies",
                    "Warfighting Function": "Intelligence",
                    "Ingested Records": len(grp),
                }
            )
    if not vk_inc.empty:
        ont_ledger_rows.append({"Operational Domain": "Civil Infrastructure", "Node Class": "Civil-Infrastructure Nodes", "Infrastructure Class": "Civil Infrastructure", "Dependency Class": "Civil-Infrastructure Dependencies", "Warfighting Function": "Sustainment", "Ingested Records": len(vk_inc)})
    if not lac_df.empty:
        ont_ledger_rows.append({"Operational Domain": "Political", "Node Class": "Political Nodes", "Infrastructure Class": "Governance Infrastructure", "Dependency Class": "Political Dependencies", "Warfighting Function": "Command and Control", "Ingested Records": len(lac_df)})
    if not isel_obs.empty:
        ont_ledger_rows.append({"Operational Domain": "Information", "Node Class": "Information Nodes", "Infrastructure Class": "Information Infrastructure", "Dependency Class": "Information Dependencies", "Warfighting Function": "Intelligence", "Ingested Records": len(isel_obs)})
    ont_ledger = pd.DataFrame(ont_ledger_rows)
    domain_totals = ont_ledger.groupby("Operational Domain", as_index=False)["Ingested Records"].sum().sort_values("Ingested Records", ascending=False)

    t1, t2, t3, t4, t5, t6 = st.tabs(
        [
            "1. SSEMS Geospatial & Ontology Atlas",
            "2. SSEMS Commands, Threats & Nuclear Ledgers",
            "3. Maritime Infrastructure & Nodes",
            "4. Air, Space & Electromagnetic Domains",
            "5. Cyber & Civil Infrastructure (Vk)",
            "6. Information, Political & Economic (UESS/ISEL)",
        ]
    )

    # =========================================================================
    # TAB 1: SSEMS GEOSPATIAL & ONTOLOGY ATLAS
    # =========================================================================
    with t1:
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("SSEMS Spatial Anchors", f"{len(ssems_nodes_f)}")
        c2.metric("Strategic Corridors", f"{ont_corridors['Corridor'].nunique()}" if not ont_corridors.empty else "0")
        c3.metric("Registered Flank Nodes", f"{len(ag):,}" if not ag.empty else "0")
        c4.metric("Mapped Ontology Domains", f"{ont_ledger['Operational Domain'].nunique()}")
        c5.metric("Total Projected Records", f"{int(ont_ledger['Ingested Records'].sum()):,}")

        traces = [
            dict(
                name="SSEMS Governing Spatial Anchors",
                lat=ssems_nodes_f["Latitude"],
                lon=ssems_nodes_f["Longitude"],
                text=[f"<b>{r['Node ID']}</b> ({r['Cluster']})<br>{r['Installation / Node']}<br>Role: {r['Role']}" for _, r in ssems_nodes_f.iterrows()],
                marker=dict(size=12, color="#d62728", opacity=0.95),
            )
        ]
        if not ag.empty:
            geo = ag.groupby(["Geographic Focus", "Region", "Region_Lat", "Region_Lon"], as_index=False).agg(
                Nodes=("NodeID", "count"),
                Mean_Vuln=("Vulnerability Level (1-5)", "mean"),
            )
            traces.append(
                dict(
                    name="Environmental Ontology Node Clusters",
                    lat=geo["Region_Lat"],
                    lon=geo["Region_Lon"],
                    text=[f"<b>{r['Geographic Focus']}</b> ({r['Region']})<br>Nodes: {r['Nodes']}<br>Mean Vulnerability: {r['Mean_Vuln']:.2f}/5" for _, r in geo.iterrows()],
                    marker=dict(size=(geo["Nodes"].clip(lower=10) ** 0.5) * 1.4 + 6, color=geo["Mean_Vuln"], colorscale="YlOrRd", cmin=1, cmax=5, showscale=True, colorbar=dict(title="Vulnerability", x=1.02), opacity=0.75),
                )
            )
        if not ont_corridors.empty:
            cf = ont_corridors.dropna(subset=["Latitude", "Longitude"])
            traces.append(
                dict(
                    name="Strategic Corridor Landing Sites",
                    lat=cf["Latitude"],
                    lon=cf["Longitude"],
                    text=[f"<b>{r['Corridor']}</b><br>{r['Landing Point']} ({r['Country']})<br>Subsea Infrastructure: {r['Subsea Cable']}" for _, r in cf.iterrows()],
                    marker=dict(size=8, color="#1f77b4", opacity=0.85),
                )
            )

        render_chart(build_tile_map(traces, 57.5, 4.0, 2.3, map_style, "SSEMS Governing Geospatial Mesh & Environmental Ontology Nodes", height=560), map_chart=True)

        col_ol, col_or = st.columns([1.15, 1])
        with col_ol:
            render_chart(px.bar(domain_totals, x="Operational Domain", y="Ingested Records", color="Operational Domain", log_y=True, title="Projected Telemetry by Official Ontology Domain (Log Scale)"))
        with col_or:
            summary_dom = ont_ledger.groupby(["Operational Domain", "Node Class", "Infrastructure Class", "Dependency Class"], as_index=False)["Ingested Records"].sum().sort_values("Ingested Records", ascending=False)
            st.markdown("#### Ontology Projection Summary")
            st.dataframe(summary_dom, use_container_width=True, hide_index=True)

        with st.expander("Official Ontology Reference Dictionary (11 Dimensions)"):
            ont_dict = {
                "Corridor Matrix": ont_matrix,
                "Strategic Corridors": ont_corridors,
                "Operational Domains": ont_domains,
                "Node Classes": ont_nodes,
                "Infrastructure Classes": ont_infra,
                "Dependency Classes": ont_dep,
                "Actor Classes": ont_actor,
                "Edge / Relationship Classes": ont_edges,
                "Atlas Classes": ont_atlases,
                "Warfighting Functions": ont_wf,
                "Operational Capabilities": ont_cap,
            }
            sel_ont = st.selectbox("Ontology Dimension", list(ont_dict.keys()), key="t1_ont_dim")
            df_o = ont_dict[sel_ont]
            if not df_o.empty:
                st.dataframe(df_o.astype("string"), use_container_width=True, hide_index=True)

    # =========================================================================
    # TAB 2: SSEMS COMMANDS, THREATS & NUCLEAR LEDGERS
    # =========================================================================
    with t2:
        s1, s2, s3, s4, s5 = st.columns(5)
        s1.metric("SSEMS Campaigns", f"{len(ssems_camp_f)}")
        s2.metric("SSEMS Pressure Vectors", f"{len(ssems_threat_f)}")
        s3.metric("Forward Command Bases", f"{len(ssems_base_f)}")
        s4.metric("Nuclear / Strategic Sites", f"{len(ssems_nuc_f)}")
        s5.metric("Linguistic / Dialect Nodes", f"{len(ssems_ling_f)}")

        st.markdown("#### SSEMS Active Military Campaigns & Operational Framework Ledgers")
        st.dataframe(ssems_camp_f, use_container_width=True, hide_index=True)

        st.markdown("#### SSEMS Cross-Domain Pressure Vectors & Vulnerability Matrices")
        st.dataframe(ssems_threat_f, use_container_width=True, hide_index=True)

        col_b, col_n = st.columns(2)
        with col_b:
            st.markdown("#### SSEMS Military Command & Forward Base Ledgers")
            st.dataframe(ssems_base_f, use_container_width=True, hide_index=True)
        with col_n:
            st.markdown("#### SSEMS Strategic Nuclear Infrastructure & Material Storage")
            st.dataframe(ssems_nuc_f, use_container_width=True, hide_index=True)

        col_m, col_l = st.columns(2)
        with col_m:
            st.markdown("#### SSEMS Maritime Architecture & Sea Region Ledgers")
            st.dataframe(ssems_mar_f, use_container_width=True, hide_index=True)
        with col_l:
            st.markdown("#### SSEMS Linguistic Architecture & Regional Dialect Ledgers")
            st.dataframe(ssems_ling_f, use_container_width=True, hide_index=True)

        with st.expander("SSEMS Spatial Coordinate Mesh Reference (NODE-CL01 to NODE-CL05)"):
            st.dataframe(ssems_nodes_f, use_container_width=True, hide_index=True)

    # =========================================================================
    # TAB 3: MARITIME INFRASTRUCTURE & NODES
    # =========================================================================
    with t3:
        ais_grid = raw_datasets["ais_grid_01deg_pivoted.csv"]
        ais_sum = raw_datasets["ais_corridor_summary.csv"]
        sub_cables = raw_datasets["submarine_cables.csv"]
        landing_pts = raw_datasets["cable_landing_points.csv"]

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Maritime Nodes (0.1° Cells)", f"{len(ais_grid):,}" if not ais_grid.empty else "0")
        m2.metric("Subsea Infrastructure Segments", f"{len(sub_cables):,}" if not sub_cables.empty else "0")
        m3.metric("Maritime Landing Nodes", f"{len(landing_pts):,}" if not landing_pts.empty else "0")
        m4.metric("Subsea Corridor Disruptions", f"{len(subsea_inc):,}" if not subsea_inc.empty else "0")

        if not ais_grid.empty:
            ag_m = ais_grid.copy()
            ag_m["Strategic Corridor"] = [
                "Baltic Sea Corridor" if (r["corridor"] == "T-BN" and r["lon_01"] >= 9.0) else THEATER_TO_CORRIDOR.get(r["corridor"], "North Sea Corridor")
                for _, r in ag_m.iterrows()
            ]
            af1, af2, af3 = st.columns(3)
            yrs = sorted(ag_m["year"].dropna().unique().tolist())
            sel_yr = af1.selectbox("Observation Year", yrs, index=len(yrs) - 1, key="t3_yr")
            cors = ["All Corridors"] + sorted(ag_m["Strategic Corridor"].unique().tolist())
            sel_c = af2.selectbox("Strategic Corridor", cors, key="t3_cor")
            ship_cols = [c for c in ag_m.columns if c not in ("year", "corridor", "lat_01", "lon_01", "Strategic Corridor")]
            sel_sh = af3.selectbox("Maritime Vessel Class", ship_cols, index=ship_cols.index("ALL_SHIPTYPES") if "ALL_SHIPTYPES" in ship_cols else 0, key="t3_ship")

            ag_p = ag_m[ag_m["year"] == sel_yr]
            if sel_c != "All Corridors":
                ag_p = ag_p[ag_p["Strategic Corridor"] == sel_c]
            ag_p = ag_p[ag_p[sel_sh] > 0].nlargest(3000, sel_sh)

            m_traces = [
                dict(
                    name="SSEMS Maritime Chokepoints & Anchors",
                    lat=ssems_nodes_f["Latitude"],
                    lon=ssems_nodes_f["Longitude"],
                    text=[f"<b>{r['Node ID']}</b><br>{r['Installation / Node']}" for _, r in ssems_nodes_f.iterrows()],
                    marker=dict(size=10, color="#111111", opacity=0.9),
                )
            ]
            if not ag_p.empty:
                m_traces.append(
                    dict(
                        name=f"Maritime Nodes ({sel_sh})",
                        lat=ag_p["lat_01"],
                        lon=ag_p["lon_01"],
                        text=[f"<b>{r['Strategic Corridor']} ({r['year']})</b><br>Vessel Class ({sel_sh}): {r[sel_sh]:,.1f}" for _, r in ag_p.iterrows()],
                        marker=dict(size=6, color=ag_p[sel_sh].clip(upper=ag_p[sel_sh].quantile(0.95)), colorscale="YlOrRd", showscale=True, colorbar=dict(title="Vessel Density", x=1.02), opacity=0.75),
                    )
                )
            if not landing_pts.empty:
                lp = landing_pts.dropna(subset=["lat", "lon"])
                lp = lp[lp["lat"].between(48, 72) & lp["lon"].between(-32, 32)]
                m_traces.append(dict(name="Maritime Infrastructure Landing Nodes", lat=lp["lat"], lon=lp["lon"], text=lp["name"], marker=dict(size=5, color="#17a2b8", opacity=0.6)))
            if not subsea_inc.empty:
                si = subsea_inc.dropna(subset=["Latitude", "Longitude"])
                m_traces.append(dict(name="Subsea Infrastructure Disruptions", lat=si["Latitude"], lon=si["Longitude"], text=[f"<b>{r['Infrastructure_Type']}</b><br>{r['Location']}" for _, r in si.iterrows()], marker=dict(size=10, color="#6f42c1", opacity=0.95)))
            render_chart(build_tile_map(m_traces, 58.5, 11.0, 3.2, map_style, f"Maritime Infrastructure, SSEMS Anchors & Vessel Activity ({sel_sh}, {sel_yr})"), map_chart=True)

        if not ais_sum.empty:
            as_p = ais_sum[ais_sum["ship_type"] != "ALL_SHIPTYPES"].copy()
            as_p["Strategic Corridor"] = as_p["corridor"].map(THEATER_TO_CORRIDOR).fillna(as_p["corridor"])
            render_chart(px.bar(as_p, x="ship_type", y="total_density", color="year", facet_col="Strategic Corridor", barmode="group", title="Maritime Density by Vessel Class & Strategic Corridor"))

    # =========================================================================
    # TAB 4: AIR, SPACE & ELECTROMAGNETIC DOMAINS
    # =========================================================================
    with t4:
        av = raw_datasets["aviation_tracks.csv"]
        dr = raw_datasets["drone_incursions_2026.csv"]
        gc = raw_datasets["gnss_constellations.csv"]
        sat = raw_datasets["active_satellites.csv"]

        a1, a2, a3, a4 = st.columns(4)
        a1.metric("Air Nodes (Flight Tracks)", f"{len(av):,}" if not av.empty else "0")
        a2.metric("Air Domain Intrusion Events", f"{len(dr):,}" if not dr.empty else "0")
        a3.metric("Space Navigation Nodes (GNSS)", f"{len(gc):,}" if not gc.empty else "0")
        a4.metric("Active Orbital Space Nodes", f"{len(sat):,}" if not sat.empty else "0")

        if not gnss_monthly.empty:
            obs_g = gnss_monthly[gnss_monthly["Data_Status"] == "Observed"]
            g_mean = obs_g.groupby("Country", as_index=False).agg(Mean_Interference=("Mean_Interference_Percent", "mean"))
            col_g1, col_g2 = st.columns(2)
            with col_g1:
                fig_gm = px.choropleth(g_mean, locations="Country", locationmode="country names", color="Mean_Interference", color_continuous_scale="Reds", title="Electromagnetic Domain: Mean GNSS Interference (%)")
                fig_gm.update_geos(projection_type="mercator", lataxis_range=[44, 72], lonaxis_range=[-25, 35], showcountries=True)
                render_chart(fig_gm)
            with col_g2:
                top_c = g_mean.sort_values("Mean_Interference", ascending=False).head(6)["Country"].tolist()
                render_chart(px.line(obs_g[obs_g["Country"].isin(top_c)], x="Month", y="Mean_Interference_Percent", color="Country", title="Electromagnetic Domain: Monthly GNSS Interference"))

        if not gnss_events.empty:
            ge = gnss_events.dropna(subset=["Latitude", "Longitude"])
            render_chart(
                build_tile_map(
                    [dict(name="Electromagnetic Degradation Events", lat=ge["Latitude"], lon=ge["Longitude"], text=[f"<b>{r['Region']}</b><br>Duration: {r['Duration_Seconds']}s | HDOP: {r['HDOP']}" for _, r in ge.iterrows()], marker=dict(size=9, color="#ff7f0e", opacity=0.85))],
                    63.0, 15.0, 3.0, map_style, "Electromagnetic Domain: Observed GNSS Degradation Events", height=420,
                ),
                map_chart=True,
            )

        col_d1, col_d2 = st.columns(2)
        with col_d1:
            if not dr.empty:
                d_tmp = dr.copy()
                d_tmp["Date"] = pd.to_datetime(d_tmp["event_date"], errors="coerce")
                d_cnt = d_tmp.dropna(subset=["Date"]).groupby(d_tmp["Date"].dt.to_period("M").astype(str)).size().reset_index(name="Events")
                d_cnt.columns = ["Month", "Events"]
                render_chart(px.bar(d_cnt, x="Month", y="Events", title="Air Domain: 2026 Unmanned Incursions by Month"))
        with col_d2:
            if not sat.empty:
                render_chart(px.histogram(sat.dropna(subset=["inclination"]), x="inclination", nbins=40, title="Space Domain: Active Orbital Node Inclination Distribution"))

        if not sat.empty or not gc.empty:
            st.markdown("#### Space Domain: 3D Orbital Regimes & GNSS Constellations")
            show_leo_cloud = st.checkbox("Show all 16,059 LEO points (uncheck for clear Earth & MEO/GEO/GSO/HEO view)", value=True, key="t4_show_leo")
            sat_plot = sat if show_leo_cloud else sat[sat["mean_motion"] < 11.25] if not sat.empty and "mean_motion" in sat.columns else sat
            fig_orb, reg_cnt = build_space_orbit_3d_fig(sat_plot, gc, data_dir)
            col_o1, col_o2 = st.columns([1.6, 1])
            with col_o1:
                st.plotly_chart(fig_orb, use_container_width=True, config={"displaylogo": False})
            with col_o2:
                if not reg_cnt.empty:
                    fig_rb = px.bar(
                        reg_cnt,
                        x="Regime",
                        y="Objects",
                        color="Regime",
                        text="Objects",
                        log_y=True,
                        color_discrete_map={"LEO": "#00E676", "MEO": "#FF40FF", "GEO": "#00E5FF", "GSO": "#B388FF", "HEO": "#FF5252"},
                        title="Active Orbital Nodes by Regime (Log Scale)",
                    )
                    fig_rb.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False)
                    fig_rb.update_yaxes(
                        type="log",
                        range=[1, 4.6],
                        tickvals=[10, 100, 1000, 10000],
                        ticktext=["10", "100", "1,000", "10,000"],
                    )
                    fig_rb.update_layout(height=600, showlegend=False, margin=dict(l=20, r=20, t=76, b=40))
                    st.plotly_chart(fig_rb, use_container_width=True, config={"displaylogo": False})

        st.divider()
        st.markdown("#### Electromagnetic & Spoofing Signature Profiles (Illustrative Event Models)")
        st.caption(
            "Visual representations of what RF spectrum, position dispersion, and spoofing takeover signatures "
            "look like when documented interference events occur (illustrative profiles, not measured IQ captures)."
        )
        render_chart(build_gnss_signature_and_dispersion_fig())
        render_chart(build_gnss_spectrogram_fig())

    # =========================================================================
    # TAB 5: CYBER & CIVIL INFRASTRUCTURE (Vk)
    # =========================================================================
    with t5:
        eu = raw_datasets["cyber_incidents_eurepoc.csv"]
        kev = raw_datasets["cisa_kev.csv"]
        ep = raw_datasets["energy_dayahead_prices.csv"]

        e1, e2, e3, e4 = st.columns(4)
        e1.metric("Cyber Domain Incidents", f"{len(eu):,}" if not eu.empty else "0")
        e2.metric("Cyber Vulnerability Advisories", f"{len(kev):,}" if not kev.empty else "0")
        e3.metric("Civil Infrastructure Price Series", f"{len(ep):,}" if not ep.empty else "0")
        e4.metric("Physical Infrastructure Incidents", f"{len(vk_inc):,}" if not vk_inc.empty else "0")

        col_c1, col_c2 = st.columns(2)
        with col_c1:
            if not eu.empty:
                eu_tmp = eu.copy()
                eu_tmp["Month"] = pd.to_datetime(eu_tmp["start_date"], errors="coerce").dt.to_period("M").dt.to_timestamp()
                eu_m = eu_tmp.dropna(subset=["Month"])
                eu_m = eu_m[eu_m["Month"] >= "2020-01-01"].groupby("Month", as_index=False).size().rename(columns={"size": "Incidents"})
                fig_eum = go.Figure()
                fig_eum.add_trace(go.Scatter(x=eu_m["Month"], y=eu_m["Incidents"], mode="lines+markers", line=dict(color="#111111", width=2), marker=dict(color="#111111", size=5), fill="tozeroy", fillcolor="rgba(74,144,217,0.25)", name="Cyber Incidents"))
                fig_eum.update_layout(title="Cyber Domain: Monthly Recorded Incidents (2020+)", yaxis_title="Incident records")
                render_chart(fig_eum)
        with col_c2:
            if not kev.empty:
                ck_tmp = kev.copy()
                ck_tmp["Year"] = pd.to_datetime(ck_tmp["date_added"], errors="coerce").dt.year
                ck_yr = ck_tmp.dropna(subset=["Year"]).groupby(["Year", "known_ransomware_campaign_use"], as_index=False).size().rename(columns={"size": "Vulnerabilities"})
                render_chart(px.bar(ck_yr, x="Year", y="Vulnerabilities", color="known_ransomware_campaign_use", title="Cyber Infrastructure: Exploited Vulnerabilities by Ransomware Linkage"))

        if not ep.empty:
            ep_df = ep.copy()
            ep_df["Date"] = pd.to_datetime(ep_df["timestamp_utc"], errors="coerce").dt.floor("D")
            ep_df["price_eur_mwh"] = pd.to_numeric(ep_df["price_eur_mwh"], errors="coerce")
            areas = sorted(ep_df["price_area"].dropna().unique().tolist())
            sel_areas = st.multiselect("Civil Infrastructure Power Zones", areas, default=areas[:6], key="t5_ep_areas")
            daily_ep = ep_df[ep_df["price_area"].isin(sel_areas)].dropna(subset=["Date", "price_eur_mwh"]).groupby(["Date", "price_area"], as_index=False)["price_eur_mwh"].mean()
            render_chart(px.line(daily_ep, x="Date", y="price_eur_mwh", color="price_area", title="Civil Infrastructure Dependencies: Daily Mean Power Price (EUR/MWh)"))

        if not vk_inc.empty:
            in_sc = vk_inc[vk_inc["Control_or_Censored_Flag"] == "In-Scope Incident"]
            vk_c1, vk_c2 = st.columns(2)
            with vk_c1:
                render_chart(px.box(in_sc.dropna(subset=["Outage_Duration_Hours"]), x="Infrastructure_Domain", y="Outage_Duration_Hours", log_y=True, title="Civil & Energy Infrastructure Vulnerability (Vk): Outage Duration by Domain"))
            with vk_c2:
                vk_loss = in_sc.groupby("Infrastructure_Domain", as_index=False).agg(
                    Mean_Asset_Loss=("Asset_Availability_Loss_Fraction", "mean"),
                    Mean_Service_Loss=("Service_Capacity_Loss_Fraction", "mean"),
                ).melt(id_vars="Infrastructure_Domain", var_name="Metric", value_name="Loss_Fraction")
                render_chart(px.bar(vk_loss, x="Loss_Fraction", y="Infrastructure_Domain", color="Metric", barmode="group", orientation="h", title="Kinetic Vulnerability (Vk): Asset vs. Service Capacity Loss"))
            if not vk_models.empty:
                with st.expander("Kinetic Vulnerability (Vk) Domain Calibration Models"):
                    st.dataframe(vk_models.dropna(how="all").astype("string"), use_container_width=True, hide_index=True)

    # =========================================================================
    # TAB 6: INFORMATION, POLITICAL & ECONOMIC (UESS / ISEL)
    # =========================================================================
    with t6:
        gov = raw_datasets["governance.csv"]
        gdp = raw_datasets["gdp.csv"]
        dis = raw_datasets["disinformation.csv"]

        u1, u2, u3, u4 = st.columns(4)
        u1.metric("Information Domain Events", f"{len(dis):,}" if not dis.empty else "0")
        u2.metric("Political Domain Baselines", f"{len(gov):,}" if not gov.empty else "0")
        u3.metric("Economic Domain Profiles", f"{len(gdp):,}" if not gdp.empty else "0")
        u4.metric("ISEL Coded Observations", f"{len(isel_obs):,}" if not isel_obs.empty else "0")

        if not isel_summary.empty:
            isel_map_metric = st.radio(
                "ISEL Geospatial Layer",
                ["Mean_Vd", "Mean_LAC", "Mean_CR_Boundary"],
                horizontal=True,
                key="t6_isel_map_metric",
            )
            fig_isel_choro = px.choropleth(
                isel_summary,
                locations="Country",
                locationmode="country names",
                color=isel_map_metric,
                hover_name="Country",
                hover_data=["Observations", "Mean_Vd", "Mean_LAC", "Mean_CR_Boundary"],
                color_continuous_scale="YlOrRd" if isel_map_metric == "Mean_Vd" else "Viridis",
                title=f"ISEL Operational Assessment Map ({isel_map_metric})",
            )
            fig_isel_choro.update_geos(projection_type="mercator", lataxis_range=[39, 62], lonaxis_range=[12, 48], showcountries=True)
            render_chart(fig_isel_choro)

        col_u1, col_u2 = st.columns(2)
        with col_u1:
            if not isel_summary.empty:
                fig_is = px.scatter(isel_summary, x="Mean_LAC", y="Mean_Vd", size="Observations", color="Country", text="Country", title="Political & Information Resilience: Mean Vd vs. LAC")
                fig_is.update_traces(textposition="top center")
                render_chart(fig_is)
        with col_u2:
            if not uess_blk.empty:
                render_chart(px.pie(uess_blk, names="Block", values="Trace_Share", hole=0.45, title="UESS Analytical Block Covariance Share"))
            elif not isel_obs.empty and "STATE" in isel_obs.columns:
                st_cnt = isel_obs["STATE"].value_counts().reset_index()
                st_cnt.columns = ["State", "Observations"]
                render_chart(px.pie(st_cnt, names="State", values="Observations", hole=0.45, color="State", color_discrete_map={"OUT-CR": "#C8102E", "OUT-BO": "#E69F00", "OUT-EQ": "#009E73"}, title="ISEL Thermostatic State Distribution"))

        st.markdown("#### Governance, CPI, and GDP (Separated Panels)")
        sep_c1, sep_c2, sep_c3 = st.columns(3)
        with sep_c1:
            if not gov.empty:
                wgi_cols = ["Voice & Accountability", "Political Stability", "Government Effectiveness", "Regulatory Quality", "Rule of Law", "Control of Corruption"]
                g_yr = gov[gov["Year"] == gov["Year"].max()].copy()
                g_yr["WGI Mean"] = g_yr[wgi_cols].mean(axis=1)
                render_chart(px.bar(g_yr.sort_values("WGI Mean"), x="WGI Mean", y="Country", orientation="h", title=f"Governance (WGI Mean, {int(gov['Year'].max())})"))
        with sep_c2:
            if not gov.empty and "CPI score" in gov.columns:
                c_yr = gov[gov["Year"] == gov["Year"].max()].copy()
                render_chart(px.bar(c_yr.sort_values("CPI score"), x="CPI score", y="Country", orientation="h", title=f"Corruption Perceptions Index (CPI, {int(gov['Year'].max())})"))
        with sep_c3:
            if not gdp.empty:
                gdp_cols = [c for c in gdp.columns if c.startswith("GDP ")]
                if gdp_cols:
                    gdp_m = gdp.melt(id_vars=["Country"], value_vars=gdp_cols, var_name="Year", value_name="GDP_USD")
                    gdp_m["Year"] = gdp_m["Year"].str.extract(r"(20\d{2})")
                    gdp_m["GDP_Trillions"] = pd.to_numeric(gdp_m["GDP_USD"], errors="coerce") / 1e12
                    render_chart(px.line(gdp_m.dropna(subset=["GDP_Trillions"]), x="Year", y="GDP_Trillions", color="Country", markers=True, title="Economic Domain: GDP (Trillions USD, 2020–2025)"))

        col_a1, col_a2 = st.columns(2)
        with col_a1:
            if not hist_cce.empty and not cyber_cce.empty:
                cce_cols = ["CCE-1", "CCE-2", "CCE-3", "CCE-4", "CCE-5"]
                h_sum = hist_cce[cce_cols].sum()
                m_sum = cyber_cce[cce_cols].sum()
                cce_comp = pd.DataFrame({"Phase": cce_cols, "Historical (%)": (h_sum / h_sum.sum() * 100).round(1).values, "Modern (%)": (m_sum / m_sum.sum() * 100).round(1).values}).melt(id_vars="Phase", var_name="Era", value_name="Share (%)")
                render_chart(px.bar(cce_comp, x="Phase", y="Share (%)", color="Era", barmode="group", title="CCE Indicator Comparison by Period"))
        with col_a2:
            if not dis.empty:
                dm_cnt = dis["dominant_marker"].value_counts().head(12).reset_index()
                dm_cnt.columns = ["Information Marker", "Records"]
                render_chart(px.bar(dm_cnt, x="Records", y="Information Marker", orientation="h", title="Information Domain: Top 12 Narrative Markers"))

        if not gfc_inc.empty:
            gfc_clean = gfc_inc.dropna(subset=["Incident_ID", "Total_Latency_Hours"])
            if not gfc_clean.empty:
                fig_lat = px.bar(gfc_clean.sort_values("Total_Latency_Hours"), x="Total_Latency_Hours", y="Incident_Name", color="Domain", orientation="h", title="Observed Decision Latency by Incident")
                fig_lat.update_layout(height=max(420, min(850, 120 + 30 * len(gfc_clean))))
                render_chart(fig_lat)

        if not lac_df.empty:
            st.markdown("#### Legitimacy Absorption Capacity (LAC) Trajectories (2023–2025)")
            lac_plot = lac_df.copy()
            lac_plot["Year"] = lac_plot["Year"].astype(int).astype(str)
            lac_c1, lac_c2 = st.columns([1.3, 1])
            with lac_c1:
                fig_lac = px.line(
                    lac_plot.sort_values(["Country", "Year"]),
                    x="Year", y="LAC", color="Country", markers=True,
                    title="Country-Year LAC Trajectory (2023–2025)",
                )
                fig_lac.update_xaxes(type="category")
                fig_lac.update_layout(height=440, hovermode="x unified")
                render_chart(fig_lac)
            with lac_c2:
                lac_piv = lac_plot.pivot(index="Country", columns="Year", values="LAC").dropna()
                if "2023" in lac_piv.columns and "2025" in lac_piv.columns:
                    lac_delta = (lac_piv["2025"] - lac_piv["2023"]).reset_index(name="LAC_Change")
                    lac_delta["Direction"] = lac_delta["LAC_Change"].apply(lambda v: "Gain" if v >= 0 else "Erosion")
                    fig_ld = px.bar(
                        lac_delta.sort_values("LAC_Change"),
                        x="LAC_Change", y="Country", color="Direction", orientation="h",
                        color_discrete_map={"Gain": "#009E73", "Erosion": "#C8102E"},
                        title="Net LAC Shift (2023 to 2025)",
                    )
                    fig_ld.update_layout(height=440)
                    render_chart(fig_ld)
            with st.expander("Country-Year LAC Reference Table"):
                st.dataframe(lac_df, use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("### Findings Brief")
        rpt = Path(report_path)
        if rpt.exists():
            st.markdown(rpt.read_text(encoding="utf-8"))
        else:
            st.info(f"Markdown brief not found at: {rpt}")


if __name__ == "__main__":
    main()