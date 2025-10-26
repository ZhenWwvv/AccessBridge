import dash
import dash_leaflet as dl
import dash_leaflet.express as dlx
import dash_core_components as dcc
import dash_html_components as html
import dash_bootstrap_components as dbc
from dash.dependencies import Input, Output
import pandas as pd
import numpy as np
import json
import plotly.express as px
import plotly.graph_objects as go
import branca.colormap as cm
from dash_extensions.javascript import Namespace

from dash_extensions.javascript import arrow_function, assign

# Load GeoJSON data
with open("mexico-with-counties_1080.geojson", encoding="utf-8") as f:
    geojson = json.load(f)
# Load the new data from the uploaded dataset
file_path = "./data/GobiernoElectronico.xlsx"
df_gobierno = pd.read_excel(file_path, skiprows=4, header=0)
df_gobierno.columns = ["Year", "State", "Estimations"]

# State data
states = [
    {"id": 1, "name": "Aguascalientes", "code": "AG", "lat": 21.8853, "lon": -102.2916},
    {
        "id": 2,
        "name": "Baja California",
        "code": "BC",
        "lat": 30.8406,
        "lon": -115.2838,
    },
    {
        "id": 3,
        "name": "Baja California Sur",
        "code": "BS",
        "lat": 26.0444,
        "lon": -111.6661,
    },
    {"id": 4, "name": "Campeche", "code": "CM", "lat": 19.8301, "lon": -90.5349},
    {"id": 7, "name": "Chiapas", "code": "CS", "lat": 16.7569, "lon": -93.1292},
    {"id": 8, "name": "Chihuahua", "code": "CH", "lat": 28.6330, "lon": -106.0691},
    {
        "id": 5,
        "name": "Coahuila de Zaragoza",
        "code": "CO",
        "lat": 27.0587,
        "lon": -101.7068,
    },
    {"id": 6, "name": "Colima", "code": "CL", "lat": 19.1223, "lon": -104.0072},
    {"id": 10, "name": "Durango", "code": "DG", "lat": 24.5593, "lon": -104.6576},
    {"id": 11, "name": "Guanajuato", "code": "GT", "lat": 21.0190, "lon": -101.2574},
    {"id": 12, "name": "Guerrero", "code": "GR", "lat": 17.4392, "lon": -99.5451},
    {"id": 13, "name": "Hidalgo", "code": "HG", "lat": 20.0911, "lon": -98.7624},
    {"id": 14, "name": "Jalisco", "code": "JA", "lat": 20.6597, "lon": -103.3496},
    {
        "id": 9,
        "name": "Ciudad de México",
        "code": "CX",
        "lat": 19.4326,
        "lon": -99.1332,
    },
    {"id": 15, "name": "México", "code": "MX", "lat": 19.4969, "lon": -99.7233},
    {
        "id": 16,
        "name": "Michoacán de Ocampo",
        "code": "MI",
        "lat": 19.5665,
        "lon": -101.7068,
    },
    {"id": 17, "name": "Morelos", "code": "MO", "lat": 18.6813, "lon": -99.1013},
    {"id": 18, "name": "Nayarit", "code": "NA", "lat": 21.7514, "lon": -104.8455},
    {"id": 19, "name": "Nuevo León", "code": "NL", "lat": 25.6866, "lon": -100.3161},
    {"id": 20, "name": "Oaxaca", "code": "OA", "lat": 17.0732, "lon": -96.7266},
    {"id": 21, "name": "Puebla", "code": "PU", "lat": 19.0413, "lon": -98.2062},
    {"id": 22, "name": "Querétaro", "code": "QT", "lat": 20.5888, "lon": -100.3899},
    {"id": 23, "name": "Quintana Roo", "code": "QR", "lat": 19.1817, "lon": -88.4791},
    {
        "id": 24,
        "name": "San Luis Potosí",
        "code": "SL",
        "lat": 22.1565,
        "lon": -100.9855,
    },
    {"id": 25, "name": "Sinaloa", "code": "SI", "lat": 24.8091, "lon": -107.3940},
    {"id": 26, "name": "Sonora", "code": "SO", "lat": 29.0729, "lon": -110.9559},
    {"id": 27, "name": "Tabasco", "code": "TB", "lat": 17.8409, "lon": -92.6189},
    {"id": 28, "name": "Tamaulipas", "code": "TM", "lat": 23.7417, "lon": -99.1456},
    {"id": 29, "name": "Tlaxcala", "code": "TL", "lat": 19.3139, "lon": -98.2400},
    {
        "id": 30,
        "name": "Veracruz de Ignacio de la Llave",
        "code": "VE",
        "lat": 19.1738,
        "lon": -96.1342,
    },
    {"id": 31, "name": "Yucatán", "code": "YU", "lat": 20.7099, "lon": -89.0943},
    {"id": 32, "name": "Zacatecas", "code": "ZA", "lat": 22.7709, "lon": -102.5832},
]

# Extend states with US cities
us_cities = [
    {"id": 101, "name": "New York", "code": "NY", "lat": 40.7128, "lon": -74.0060},
    {"id": 102, "name": "Los Angeles", "code": "LA", "lat": 34.0522, "lon": -118.2437},
    {"id": 103, "name": "Chicago", "code": "CHI", "lat": 41.8781, "lon": -87.6298},
    {"id": 104, "name": "Houston", "code": "HOU", "lat": 29.7604, "lon": -95.3698},
    {"id": 105, "name": "Phoenix", "code": "PHX", "lat": 33.4484, "lon": -112.0740},
]

states.extend(us_cities)

num_states = len(states)
data = {
    "StateID": [state["id"] for state in states],
    "State": [state["name"] for state in states],
    "Code": [state["code"] for state in states],
    "Labor Availability": [
        (
            np.random.randint(80, 100)
            if state["name"]
            in ["Nuevo León", "Chihuahua", "Coahuila de Zaragoza", "Tamaulipas"]
            else np.random.randint(50, 70)
        )
        for state in states
    ],
    "Tax Incentives": [
        (
            np.random.randint(40, 50)
            if state["name"]
            in ["Nuevo León", "Chihuahua", "Coahuila de Zaragoza", "Tamaulipas"]
            else np.random.randint(10, 30)
        )
        for state in states
    ],
    "Electricity Costs": np.random.randint(5, 15, num_states),
    "Transport Connectivity": [
        (
            np.random.randint(80, 100)
            if state["name"]
            in ["Nuevo León", "Chihuahua", "Coahuila de Zaragoza", "Tamaulipas"]
            else np.random.randint(50, 70)
        )
        for state in states
    ],
    "Water Availability": [
        (
            np.random.randint(80, 100)
            if state["name"]
            in ["Nuevo León", "Chihuahua", "Coahuila de Zaragoza", "Tamaulipas"]
            else np.random.randint(50, 70)
        )
        for state in states
    ],
    "Environmental Risks": [
        (
            np.random.randint(5, 20)
            if state["name"] == "Nuevo León"
            else np.random.randint(20, 50)
        )
        for state in states
    ],
}

df = pd.DataFrame(data)
df["StateID"] = df["StateID"].astype(int)
for feature in geojson["features"]:
    feature["properties"]["STATEID"] = int(feature["properties"]["STATEID"])

# Dash application
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])

app.layout = dbc.Container(
    [
        html.H1(
            "State-Level Data Visualization in Mexico", className="text-center mb-4"
        ),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.Label("Select a State", className="text-white"),
                        dcc.Dropdown(
                            id="state-dropdown",
                            options=[
                                {"label": state, "value": state}
                                for state in df["State"].unique()
                            ],
                            placeholder="Select a state",
                            className="mb-4",
                            style={"backgroundColor": "#333", "color": "#fff"},
                        ),
                        html.Div(id="selected-state", className="text-white mt-2"),
                    ],
                    width=6,
                ),
                dbc.Col(
                    [
                        html.Label("Choropleth Map Filter", className="text-white"),
                        dcc.Dropdown(
                            id="category-dropdown",
                            options=[
                                {
                                    "label": "Labor Availability",
                                    "value": "Labor Availability",
                                },
                                {"label": "Tax Incentives", "value": "Tax Incentives"},
                                {
                                    "label": "Electricity Costs",
                                    "value": "Electricity Costs",
                                },
                                {
                                    "label": "Transport Connectivity",
                                    "value": "Transport Connectivity",
                                },
                                {
                                    "label": "Water Availability",
                                    "value": "Water Availability",
                                },
                                {
                                    "label": "Environmental Risks",
                                    "value": "Environmental Risks",
                                },
                            ],
                            value="Labor Availability",
                            placeholder="Select a category for choropleth",
                            className="mb-4",
                            style={"backgroundColor": "#333", "color": "#fff"},
                        ),
                        html.Div(id="selected-category", className="text-white mt-2"),
                    ],
                    width=6,
                ),
            ],
            className="mt-3 mb-3",
        ),
        dbc.Row(
            [
                dbc.Col(
                    [
                        dl.Map(
                            id="map",
                            style={"width": "100%", "height": "600px"},
                            center=[23.6345, -102.5528],
                            zoom=5,
                        )
                    ],
                    width=12,
                ),
            ]
        ),
        dbc.Tabs(
            [
                dbc.Tab(
                    label="Labor Availability",
                    tab_id="tab-labor",
                    children=[
                        dbc.Row(
                            [
                                dbc.Col([dcc.Graph(id="chart1")], width=6),
                                dbc.Col([dcc.Graph(id="chart2")], width=6),
                            ]
                        ),
                    ],
                ),
                dbc.Tab(
                    label="Tax Incentives",
                    tab_id="tab-tax",
                    children=[
                        dbc.Row(
                            [
                                dbc.Col([dcc.Graph(id="chart3")], width=6),
                                dbc.Col([dcc.Graph(id="chart4")], width=6),
                            ]
                        ),
                    ],
                ),
                dbc.Tab(
                    label="Electricity Costs",
                    tab_id="tab-electricity",
                    children=[
                        dbc.Row(
                            [
                                dbc.Col([dcc.Graph(id="chart5")], width=6),
                                dbc.Col([dcc.Graph(id="chart6")], width=6),
                            ]
                        ),
                    ],
                ),
                dbc.Tab(
                    label="Electronic Government",
                    tab_id="tab-electronic-gov",
                    children=[
                        dbc.Row(
                            [
                                dbc.Col([dcc.Graph(id="electronic-gov-map")], width=12),
                            ]
                        ),
                    ],
                ),
            ]
        ),
        dbc.Row(
            [
                dbc.Col([dcc.Graph(id="radar-chart")], width=12),
            ]
        ),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.Label("Select City 1", className="text-white"),
                        dcc.Dropdown(
                            id="city1-dropdown",
                            options=[
                                {"label": state["name"], "value": state["name"]}
                                for state in states
                            ],
                            placeholder="Select first city",
                            className="mb-4",
                            style={"backgroundColor": "#333", "color": "#fff"},
                        ),
                    ],
                    width=6,
                ),
                dbc.Col(
                    [
                        html.Label("Select City 2", className="text-white"),
                        dcc.Dropdown(
                            id="city2-dropdown",
                            options=[
                                {"label": state["name"], "value": state["name"]}
                                for state in states
                            ],
                            placeholder="Select second city",
                            className="mb-4",
                            style={"backgroundColor": "#333", "color": "#fff"},
                        ),
                    ],
                    width=6,
                ),
            ]
        ),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.Div(id="distance-display", className="text-white mt-2"),
                        html.Div(id="selected-cities", className="text-white mt-2"),
                    ],
                    width=12,
                ),
            ]
        ),
        html.Footer(
            [
                html.Div(
                    "© 2024 AccessBridge. All rights reserved.",
                    className="text-center mt-4",
                ),
            ],
            className="footer bg-dark text-white",
        ),
    ],
    fluid=True,
    className="bg-dark text-white",
)


def create_radar_chart(state_data):
    categories = [
        "Labor Availability",
        "Tax Incentives",
        "Electricity Costs",
        "Transport Connectivity",
        "Water Availability",
        "Environmental Risks",
    ]
    fig = go.Figure()
    for _, row in state_data.iterrows():
        fig.add_trace(
            go.Scatterpolar(
                r=[
                    row["Labor Availability"],
                    row["Tax Incentives"],
                    100 - row["Electricity Costs"],
                    row["Transport Connectivity"],
                    row["Water Availability"],
                    100 - row["Environmental Risks"],
                ],
                theta=categories,
                fill="toself",
                name=row["State"],
            )
        )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        template="plotly_dark",
    )
    return fig


import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

import plotly.express as px

colors = ["#440154", "#3d417f", "#2b778b", "#38a67c", "#7bce57", "#fde725"]


import numpy as np


def determine_auto_classes(mindata, maxdata):
    interval_width = (maxdata - mindata) / 6
    return [int(mindata + i * interval_width) for i in range(6)]


def create_leaflet_map(selected_state=None, category="Labor Availability"):
    state_ids_in_geojson = set()
    updated_features_count = 0
    style = dict(
        fillColor="blue",
        weight=2,
        opacity=1,
        color="white",
        dashArray="3",
        fillOpacity=0.7,
    )
    print("create_map")
    style_handle = Namespace("dashExtensions", "default")("function0")

    # Extract and process data for automatic classes determination
    if category in df.columns:
        data_column = df[category].dropna()
        if not data_column.empty:
            classes = determine_auto_classes(df[category].min(), df[category].max())

    for feature in geojson["features"]:
        state_id = int(feature["properties"]["STATEID"])
        state_ids_in_geojson.add(state_id)
        state_data = df[df["StateID"] == state_id]

        if not state_data.empty:
            value = int(state_data[category].values[0])
            feature["properties"][category] = value
            updated_features_count += 1
        else:
            feature["properties"][category] = 0

        # Ensure the value falls within the defined classes range
        if value < min(classes):
            value = min(classes)
        elif value > max(classes):
            value = max(classes)

        geojson_layer = dl.GeoJSON(
            data=geojson,
            style=style_handle,  # use the style_handle function to style each polygon
            zoomToBounds=True,  # zooms to bounds when data changes (e.g. on load)
            zoomToBoundsOnClick=True,  # zooms to bounds of feature (e.g. polygon) on click
            hoverStyle=dict(
                weight=5, color="#666", dashArray=""
            ),  # style applied on hover
            hideout=dict(
                colorscale=colors, classes=classes, style=style, colorProp=category
            ),  # hideout data for the style_handle function
            id="geojson",
        )

    # Create color bar legend
    colorbar = dlx.categorical_colorbar(
        categories=classes,
        colorscale=colors,
        width=300,
        height=30,
        position="bottomright",
    )

    leaflet_map = dl.Map(
        center=[23.6345, -102.5528],
        zoom=5,
        children=[dl.TileLayer(), geojson_layer, colorbar],
        style={
            "width": "100%",
            "height": "600px",
            "margin": "auto",
            "display": "block",
        },
    )

    return leaflet_map


leaflet_map = None


@app.callback(
    [
        Output("chart1", "figure"),
        Output("chart2", "figure"),
        Output("chart3", "figure"),
        Output("chart4", "figure"),
        Output("chart5", "figure"),
        Output("chart6", "figure"),
        Output("radar-chart", "figure"),
        Output("map", "children"),
        Output("selected-state", "children"),
        Output("selected-category", "children"),
        Output("distance-display", "children"),
        Output("selected-cities", "children"),
    ],
    [
        Input("state-dropdown", "value"),
        Input("category-dropdown", "value"),
        Input("city1-dropdown", "value"),
        Input("city2-dropdown", "value"),
    ],
)
def update_charts(selected_state, category, city1, city2):
    global leaflet_map

    ctx = dash.callback_context
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]

    if triggered_id == "state-dropdown" and selected_state:
        filtered_df = df[df["State"] == selected_state]
    else:
        filtered_df = df

    chart1 = px.bar(
        filtered_df,
        x="State",
        y="Labor Availability",
        title="Labor Availability",
        color="Labor Availability",
        color_continuous_scale="Blues",
        template="plotly_dark",
    )
    chart2 = px.bar(
        filtered_df,
        x="State",
        y="Tax Incentives",
        title="Tax Incentives",
        color="Tax Incentives",
        color_continuous_scale="Blues",
        template="plotly_dark",
    )
    chart3 = px.line(
        filtered_df,
        x="State",
        y="Electricity Costs",
        title="Electricity Costs",
        markers=True,
        color_discrete_sequence=["#EF553B"],
        template="plotly_dark",
    )
    chart4 = px.scatter(
        filtered_df,
        x="State",
        y="Transport Connectivity",
        title="Transport Connectivity",
        size="Transport Connectivity",
        color="Transport Connectivity",
        color_continuous_scale="Blues",
        template="plotly_dark",
    )
    chart5 = px.area(
        filtered_df,
        x="State",
        y="Water Availability",
        title="Water Availability",
        template="plotly_dark",
    )
    chart6 = px.scatter(
        filtered_df,
        x="State",
        y="Environmental Risks",
        title="Environmental Risks",
        size="Environmental Risks",
        color="Environmental Risks",
        color_continuous_scale="Reds",
        template="plotly_dark",
    )
    radar_chart = create_radar_chart(filtered_df)

    leaflet_map = create_leaflet_map(selected_state, category)
    selected_state_text = (
        f"Selected State: {selected_state}" if selected_state else "No state selected"
    )
    selected_category_text = f"Selected Category: {category}"

    if city1 and city2:
        city1_data = next((item for item in states if item["name"] == city1), None)
        city2_data = next((item for item in states if item["name"] == city2), None)
        if city1_data and city2_data:
            distance = haversine(
                city1_data["lat"],
                city1_data["lon"],
                city2_data["lat"],
                city2_data["lon"],
            )
            distance_text = f"Distance between {city1} and {city2}: {distance:.2f} km"
            selected_cities_text = f"Selected Cities: {city1} and {city2}"
        else:
            distance_text = (
                "Unable to calculate distance. Please ensure both cities are selected."
            )
            selected_cities_text = ""
    else:
        distance_text = "Select two cities to calculate the distance."
        selected_cities_text = ""
    return (
        chart1,
        chart2,
        chart3,
        chart4,
        chart5,
        chart6,
        radar_chart,
        leaflet_map,
        selected_state_text,
        selected_category_text,
        distance_text,
        selected_cities_text,
    )


@app.callback(
    Output("electronic-gov-map", "figure"), [Input("state-dropdown", "value")]
)
def update_electronic_gov_time_series_chart(selected_state):
    # Filter the dataframe for the selected state if applicable
    if selected_state:
        df_filtered = df_gobierno[df_gobierno["State"] == selected_state]
    else:
        df_filtered = df_gobierno

    # Create the line chart
    fig = px.line(
        df_filtered,
        x="Year",
        y="Estimations",
        color="State",
        title="Electronic Government Interaction Over Time",
        labels={"Estimations": "Estimation Percentage"},
        template="plotly_dark",
    )

    fig.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})

    return fig


import plotly.express as px


@app.callback(
    Output("map", "children", allow_duplicate=True),
    [Input("state-dropdown", "value"), Input("category-dropdown", "value")],
    prevent_initial_call=True,
)
def update_map(selected_state, selected_category):
    print("update_map")
    if selected_category is None:
        return []

    temp_geojson = {"type": "FeatureCollection", "features": []}

    for feature in geojson["features"]:
        temp_feature = feature.copy()
        state_id = int(temp_feature["properties"]["STATEID"])

        if (
            selected_state is None
            or temp_feature["properties"]["STATE"] == selected_state
        ):
            county_code = temp_feature["properties"]["COUNTYID"]
            state_data = df[df["StateID"] == state_id]

            if not state_data.empty and selected_category in state_data.columns:
                value = int(state_data[selected_category].values[0])
                temp_feature["properties"][selected_category] = value
            else:
                temp_feature["properties"][selected_category] = 0

            temp_geojson["features"].append(temp_feature)

    try:
        category_data = {
            feature["properties"]["COUNTYID"]: feature["properties"][selected_category]
            for feature in temp_geojson["features"]
        }
    except KeyError as e:
        return []

    # Determine color scale based on the updated data
    color_scale = px.colors.sequential.Viridis

    geojson_layer = dl.GeoJSON(
        data=temp_geojson,
        id="geojson",
        options=dict(style=dict(weight=1, opacity=1, color="white", fillOpacity=0.7)),
        zoomToBounds=True,
        zoomToBoundsOnClick=True,  # zooms to bounds of feature (e.g. polygon) on click
        hoverStyle=dict(weight=5, color="#666", dashArray=""),  # style applied on hover
    )

    # Determine automatic classes for selected category
    if selected_category in df.columns:
        data_column = df[selected_category].dropna()
        if not data_column.empty:
            classes = determine_auto_classes(
                df[selected_category].min(), df[selected_category].max()
            )
            hideout_data = dict(
                colorscale=colors,
                classes=classes,
                style=dict(
                    fillColor="blue",
                    weight=2,
                    opacity=1,
                    color="white",
                    dashArray="3",
                    fillOpacity=0.7,
                ),
                colorProp=selected_category,
            )
            style_handle = Namespace("dashExtensions", "default")("function0")

            geojson_layer.options["hideout"] = hideout_data
            geojson_layer.options["style"] = style_handle
            # Update GeoJSON features with appropriate styles
            max_value = max(category_data.values())
            for feature in geojson_layer.data["features"]:
                county_code = feature["properties"]["COUNTYID"]
                value = category_data.get(county_code)
                if value is not None:
                    index = int(value * (len(color_scale) - 1) / max_value)
                    fill_color = color_scale[index if index < len(color_scale) else -1]
                    feature["properties"]["style"] = {
                        "fillColor": fill_color,
                        "color": "white",
                        "weight": 1,
                        "opacity": 1,
                        "fillOpacity": 0.7,
                    }
                else:
                    print(f"No value found for county {county_code}")
    colorbar = dlx.categorical_colorbar(
        categories=classes,
        colorscale=colors,
        width=300,
        height=30,
        position="bottomright",
    )
    leaflet_map = dl.Map(
        center=[23.6345, -102.5528],
        zoom=5,
        children=[dl.TileLayer(), geojson_layer, colorbar],
        style={
            "width": "100%",
            "height": "600px",
            "margin": "auto",
            "display": "block",
        },
    )
    return leaflet_map


# Custom CSS for dark dropdown text and background
app.index_string = """
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            .Select-menu-outer, .Select-menu {
                background-color: #333 !important;
            }
            .Select-option {
                color: #fff !important;
            }
            .footer {
                background-color: #212529 !important;
                color: #fff !important;
            }
            .bg-dark {
                background-color: #212529 !important;
            }
            body {
                background-color: #212529 !important;
                color: #fff !important;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
"""

if __name__ == "__main__":
    app.run_server(debug=True)
