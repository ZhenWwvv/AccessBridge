# Imports and Data Loading
import dash
from dash import dcc, html
from dash import no_update
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
import geopandas as gpd
import pandas as pd
import folium
from dash.dependencies import Input, Output, State
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import hashlib
import os
import requests
from branca.element import MacroElement
from branca.element import Template as JinjaTemplate



from grace_helpers import (
    load_data, rename_columns, creat_state_map, load_edu_data, load_water_data,
    df_edu, df_water, df_estate, df_sci, df_bar_chart_edu
)


GOOGLE_API_KEY = 'AIzaSyA0AQc7n3ZYPU6zr4Spv435kyoqi5kvBAc' #THis is Onur's and need to be changed before deployment. #TODO

# Create a directory for storing the map files if it doesn't exist
if not os.path.exists('maps'):
    os.makedirs('maps')

# Load standardized GeoJSON data
state_geo = gpd.read_file('shapes/state_shape/INEGI_Estatal_.shp')
muni_geo = gpd.read_file('shapes/muni_shape/muni_2018gw_standardized.shp')

# Global level data loading
# Load sectoral data
sectoral_data = pd.read_csv('data/elec_com_num_per_state.csv')

# Convert 'State ID' column to string
sectoral_data['State ID'] = sectoral_data['State ID'].astype(str)

# Convert 'ID' column in state_geo to string
state_geo['ID'] = state_geo['ID'].astype(str)

# Aggregate sectoral data
sectoral_data_agg = sectoral_data.groupby('State ID', as_index=False).agg({'Companies': 'sum', 'Number of Employees Midpoint': 'sum'})


# FOR DISTANCE FUNCTION Extract municipality names and their centroids (coordinates)
muni_geo['centroid'] = muni_geo.centroid
muni_options = [
    {'label': row['NOM_MUN'], 'value': f"{row['NOM_MUN']}, {row['centroid'].y}, {row['centroid'].x}"}
    for idx, row in muni_geo.iterrows()
]

auto_parts = rename_columns('data/Total SAIC_Exporta_Auto Parts and Accessories.xlsx')
electrical = rename_columns('data/Total SAIC_Exporta_Electrical, Electronic Equipment.xlsx')
medical = rename_columns('data/Total SAIC_Exporta_Medical Sciences Appliances.xlsx')
motor = rename_columns('data/Total SAIC_Exporta_Motor Passenger Vehicles.xlsx')

datasets = {
    'Auto Parts': auto_parts,
    'Electrical Equipment': electrical,
    'Medical Appliances': medical,
    'Motor Vehicles': motor
}

#  FOR DISTANCE FUNCTION Major US cities with their coordinates
us_cities = [
    {'label': 'New York, NY, USA', 'value': 'New York, NY, USA, 40.7128, -74.0060'},
    {'label': 'Los Angeles, CA, USA', 'value': 'Los Angeles, CA, USA, 34.0522, -118.2437'},
    {'label': 'Chicago, IL, USA', 'value': 'Chicago, IL, USA, 41.8781, -87.6298'},
    {'label': 'Houston, TX, USA', 'value': 'Houston, TX, USA, 29.7604, -95.3698'},
    {'label': 'Phoenix, AZ, USA', 'value': 'Phoenix, AZ, USA, 33.4484, -112.0740'},
    {'label': 'Philadelphia, PA, USA', 'value': 'Philadelphia, PA, USA, 39.9526, -75.1652'}
]

#  FOR DISTANCE FUNCTION Combine municipality and US cities options
dropdown_options = muni_options + us_cities

# Load standardized data
eci_df = pd.read_csv('data/Economic-Complexity-Index-Municipality.csv')
gobierno_df = pd.read_csv('data/GobiernoElectronico_standardized.csv')

# Standardize the column names in eci_df
eci_df.rename(columns={'Municipality ID': 'mun_id'}, inplace=True)
eci_df['mun_id'] = eci_df['mun_id'].astype(str).str.zfill(5)

# Filter GobiernoElectronico for the latest year
latest_year = 2023
gobierno_df_latest = gobierno_df[gobierno_df['Year'] == latest_year]

# Load and preprocess the data for the new section
workforce_data = pd.read_csv('data/workforce_2024_enoe.csv')

# Aggregate data by year, state, and occupation
agg_data = workforce_data.groupby(['Year', 'State', 'Occupation'], as_index=False).agg({
    'Workforce': 'sum',
    'Monthly Wage': 'mean'
})

# Default selection
default_occupation = agg_data['Occupation'].unique()[0]  # First occupation in the list
default_data_type = 'Workforce'  # Default data type

# Define a dictionary to map data categories to their corresponding dataframes and column names
data_categories = {
    'economic_complexity': {
        'dataframe': eci_df,
        'column': 'ECI',
        'legend': 'Economic Complexity Index',
        'key_on': 'feature.properties.CVEGEO'
    },
    'gobierno_electronico': {
        'dataframe': gobierno_df_latest,
        'column': 'Percent of Bureacracy Done via Internet',
        'legend': 'Gobierno Electronico Index',
        'key_on': 'feature.properties.NOM_ENT'
    }
}

with open('data/data_dictionary.json', 'r') as f:
    data_dictionary = json.load(f)

# Offcanvas Component
offcanvas = html.Div(
    [
        dbc.Button(
            "Data Dictionary",
            id="open-offcanvas-scrollable",
            n_clicks=0,
            className="btn btn-dark"
        ),
        dbc.Offcanvas(
            [
                html.H4("Data Dictionary"),
                html.Ul([
                    html.Li([
                        html.B(main_group + ": "),
                        html.Ul([
                            html.Li([
                                html.Span(sub["sub_category"] + ": " + sub["description"] + ", "),
                                html.A("Link", href=sub["link"], target="_blank") if sub["link"] else ""
                            ]) for sub in sub_groups
                        ])
                    ]) for main_group, sub_groups in data_dictionary.items()
                ])
            ],
            id="offcanvas-scrollable",
            scrollable=True,
            title="Data Dictionary",
            is_open=False,
            className="bg-dark text-light"
        ),
    ]
)

def create_folium_map(state_geo, muni_geo, data_category, output_dir, center=None, zoom_start=5):
    # Create a unique file name based on the selected data category
    file_name = hashlib.md5(data_category.encode()).hexdigest() + '.html'
    file_path = os.path.join(output_dir, file_name)
    
    # Check if the file already exists
    if os.path.exists(file_path):
        return file_path

    # Set default center to Mexico if not provided
    if center is None:
        center = [19.432608, -99.133209]

    m = folium.Map(location=center, zoom_start=zoom_start)

    # Add state boundaries layer
    folium.GeoJson(
        state_geo,
        name='State Boundaries',
        style_function=lambda x: {'fillColor': 'transparent', 'color': 'black', 'weight': 1.5}
    ).add_to(m)

    category_info = data_categories.get(data_category)
    if category_info:
        data = category_info['dataframe']
        column = category_info['column']
        legend = category_info['legend']
        key_on = category_info['key_on']

        # Merge with the municipal GeoDataFrame to ensure all necessary fields are present
        merged_geo = muni_geo
        if data_category == 'economic_complexity':
            merged_geo = merged_geo.merge(data, left_on='CVEGEO', right_on='mun_id', how='left')
        else:
            merged_geo = merged_geo.merge(data, left_on='NOM_ENT', right_on='State', how='left')

        # Create choropleth layer
        choropleth = folium.Choropleth(
            geo_data=merged_geo,
            name='choropleth',
            data=merged_geo,
            columns=['NOM_ENT', column] if data_category == 'gobierno_electronico' else ['CVEGEO', column],
            key_on=key_on,
            fill_color='BuPu',
            fill_opacity=0.7,
            line_opacity=0.2,
            legend_name=legend
        )
        choropleth.add_to(m)

        # Add tooltips for economic complexity
        if data_category == 'economic_complexity':
            folium.GeoJsonTooltip(
                fields=['NOM_MUN', column],
                aliases=['Municipality', 'ECI'],
                localize=True,
                sticky=False
            ).add_to(choropleth.geojson)

        # Add tooltips for gobierno electronico
        if data_category == 'gobierno_electronico':
            folium.GeoJsonTooltip(
                fields=['NOM_ENT', column],
                aliases=['State', 'Percent of Bureaucracy Done via Internet'],
                localize=True,
                sticky=False
            ).add_to(choropleth.geojson)

    folium.LayerControl().add_to(m)
    
    # Save to the file
    m.save(file_path)
    return file_path

def create_radar_chart(state_data):
    fig = go.Figure()
    categories = ['Penalized_ECI', 'Normalized_Bureaucracy', 'Normalized_Workforce', 'Normalized_NumOf_Companies']

    for _, row in state_data.iterrows():
        fig.add_trace(go.Scatterpolar(
            r=[row.get('Penalized_Normalized_ECI', 0), row.get('Normalized_Percent_of_Bureacracy_Done_via_Internet', 0), row.get('NormalizedWorkforce', 0), row.get('NormalizedCompanies', 0)],
            theta=categories,
            fill='toself',
            name=row['NOM_ENT'] if 'NOM_ENT' in row else row['State']
        ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]  # Normalized range
            )),
        showlegend=True,
        template='plotly_dark',
        title='Radar Chart for Economic Complexity, Gobierno Electronico, Workforce, and Companies'
    )
    return fig




def create_workforce_map(occupation, data_type, year, muni_geo, state_geo, workforce_data, output_dir):
    # Ensure the output directory exists
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Create a unique file name based on the selected occupation, data type, and year
    file_name = f"{occupation}_{data_type}_{year}.html"
    file_path = os.path.join(output_dir, file_name)

    # Check if the file already exists
    if os.path.exists(file_path):
        return file_path

    # Filter the workforce data based on the selected occupation and year
    filtered_data = workforce_data[(workforce_data['Occupation'] == occupation) & (workforce_data['Year'] == year)]

    # Ensure 'Municipality ID' is a string and pad with leading zeros
    filtered_data['Municipality ID'] = filtered_data['Municipality ID'].astype(str).str.zfill(5)

    # Merge the filtered data with municipal GeoDataFrame
    merged_geo = muni_geo.merge(filtered_data, left_on='CVEGEO', right_on='Municipality ID', how='left')
    merged_geo[data_type] = merged_geo[data_type].fillna(0)  # Fill NaNs with 0

    # Create a folium map
    m = folium.Map(location=[23.6345, -102.5528], zoom_start=5)

    # Add the choropleth layer
    choropleth = folium.Choropleth(
        geo_data=merged_geo,
        name='choropleth',
        data=merged_geo,
        columns=['Municipality ID', data_type],
        key_on='feature.properties.CVEGEO',
        fill_color='BuPu',
        fill_opacity=0.7,
        line_opacity=0.2,
        nan_fill_color='white',  # Assign white color to null areas
        legend_name=f'{data_type} in {year}'
    )
    choropleth.add_to(m)

    # Add tooltips
    folium.GeoJsonTooltip(
        fields=['Municipality', data_type],
        aliases=['Municipality', data_type],
        localize=True
    ).add_to(choropleth.geojson)

    # Add state boundaries layer
    folium.GeoJson(
        state_geo,
        name='State Boundaries',
        style_function=lambda x: {'fillColor': 'transparent', 'color': 'black', 'weight': 1.5}
    ).add_to(m)

    folium.LayerControl().add_to(m)

    # Save the map to a file in the specified output directory
    m.save(file_path)
    return file_path

def get_distance_duration(origin_coords, destination_coords, api_key):
    url = "https://maps.googleapis.com/maps/api/distancematrix/json"
    params = {
        "origins": origin_coords,
        "destinations": destination_coords,
        "key": api_key
    }
    response = requests.get(url, params=params)
    data = response.json()
    if data['status'] == 'OK':
        element = data['rows'][0]['elements'][0]
        if element['status'] == 'OK':
            distance = element['distance']['text']
            duration = element['duration']['text']
            return distance, duration
    return None, None

def create_sectoral_map(state_geo, sectoral_data, data_type, output_dir):
    # Ensure the output directory exists
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Merge the sectoral data with the state GeoDataFrame
    sectoral_data['State ID'] = sectoral_data['State ID'].astype(str)
    state_geo['ID'] = state_geo['ID'].astype(str)
    merged_geo = state_geo.merge(sectoral_data, left_on='ID', right_on='State ID', how='left')
    merged_geo[data_type] = merged_geo[data_type].fillna(0)  # Fill NaNs with 0

    # Create a folium map
    m = folium.Map(location=[23.6345, -102.5528], zoom_start=5)

    # Add the choropleth layer
    choropleth = folium.Choropleth(
        geo_data=merged_geo.to_json(),
        name='choropleth',
        data=merged_geo,
        columns=['ID', data_type],
        key_on='feature.properties.ID',
        fill_color='BuPu',
        fill_opacity=0.7,
        line_opacity=0.2,
        nan_fill_color='white',  # Assign white color to null areas
        legend_name=f'{data_type} by State'
    )
    choropleth.add_to(m)

    # Add tooltips
    folium.GeoJsonTooltip(
        fields=['NOMBRE', data_type],
        aliases=['State', data_type],
        localize=True
    ).add_to(choropleth.geojson)

    # Add state boundaries layer
    folium.GeoJson(
        state_geo,
        name='State Boundaries',
        style_function=lambda x: {'fillColor': 'transparent', 'color': 'black', 'weight': 1.5}
    ).add_to(m)

    folium.LayerControl().add_to(m)

    # Save the map to a file in the specified output directory
    file_name = f"{data_type}.html"
    file_path = os.path.join(output_dir, file_name)
    m.save(file_path)
    return file_path



# App Layout
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)

# Read the CSS content from the file
with open('css_styling.txt', 'r') as file:
    css_content = file.read()

app.index_string = f'''
<!DOCTYPE html>
<html>
    <head>
        {{%metas%}}
        <title>{{%title%}}</title>
        {{%favicon%}}
        {{%css%}}
        <style>{css_content}</style>
    </head>
    <body>
        {{%app_entry%}}
        <footer>
            {{%config%}}
            {{%scripts%}}
            {{%renderer%}}
        </footer>
    </body>
</html>
'''

app.layout = dbc.Container([
    # Header
    html.Br(),
    dbc.Row([
        dbc.Col(html.H1("AccessBridge Site Selection Dashboard v0.1", className="text-center"))
    ]),
    html.Br(),

    # Folium Map Section
    dbc.Row([
        dbc.Col(
            dcc.Loading(
                id="loading-folium-map",
                type="default",
                children=[
                    html.Iframe(id='folium-map', srcDoc=create_folium_map(state_geo, muni_geo, 'economic_complexity', 'maps'), width='100%', height='800')
                ],
                overlay_style={"visibility":"visible", "opacity": .5, "backgroundColor": "white"},
                custom_spinner=html.H2(["Streaming Data", dbc.Spinner(color="warning", type="grow")]),
            )
        )
    ]),
    html.Br(),
    # State and Data Category Dropdowns
    dbc.Row([
        dbc.Col(dcc.Dropdown(id='select-state', options=[{'label': state, 'value': state} for state in state_geo['NOMBRE'].unique()], placeholder="Select State")),
        dbc.Col(dcc.Dropdown(id='select-data-category', options=[
            {'label': 'Economic Complexity', 'value': 'economic_complexity'},
            {'label': 'Gobierno Electronico', 'value': 'gobierno_electronico'}
            # Add more categories here
        ], placeholder="Select Data Category"))
    ]),
    html.Br(),
    html.Hr(),
    html.Br(),

    # Site Selection Metrics Section
    dbc.Row([
        dbc.Col(html.H2("Site Selection Metrics at a Glance", className="text-center")),
    ]),
    dbc.Row([
        dbc.Col(html.P("This section provides a quick overview of the site selection metrics including bureaucracy and economic complexity across various states. Use the dropdowns to filter and visualize the data accordingly.", className="text-center")),
    ]),
    dbc.Row([
        dbc.Col(dcc.Dropdown(id='select-group', options=[
            {'label': 'Bureaucracy', 'value': 'bureaucracy'},
            {'label': 'Macroeconomic', 'value': 'macroeconomic'}
        ], placeholder="Select Group")),
        dbc.Col(dcc.Dropdown(id='select-sub-category', options=[
            {'label': 'Electronic Government', 'value': 'gobierno_electronico'},
            {'label': 'Economic Complexity', 'value': 'economic_complexity'}
        ], placeholder="Select Sub Category", value='gobierno_electronico')),
        dbc.Col(dcc.Dropdown(id='select-state-2', options=[{'label': state, 'value': state} for state in state_geo['NOMBRE'].unique()], placeholder="Select State"))
    ]),

    html.Br(),

    dbc.Row([
        dbc.Col(
            dcc.Loading(
                id="loading-category-chart",
                type="default",
                children=[
                    dcc.Graph(id='category-chart')
                ],
                overlay_style={"visibility":"visible", "opacity": .5, "backgroundColor": "white"},
                custom_spinner=html.H2(["Streaming Data", dbc.Spinner(color="warning", type="grow")]),
            ),
            width=12
        )
    ]),

    # Workforce and Salary Analysis Section
    html.Hr(),
    html.Br(),
    dbc.Row([
        dbc.Col(html.H2("Labor and Talent Analysis", className="text-center")),
    ]),
    dbc.Row([
        dbc.Col(html.P("This section provides an analysis of workforce numbers and average monthly wages across various occupations in different states over the past years. Use the dropdown and radio buttons to filter and visualize the data accordingly.", className="text-center")),
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(dcc.Dropdown(
            id='filter-dropdown',
            placeholder="Select Occupation",
            options=[{'label': occ, 'value': occ} for occ in agg_data['Occupation'].unique()],
            value=default_occupation
        ), width=12)
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(dcc.RadioItems(
            id='line-chart-data-type',
            options=[
                {'label': 'Workforce', 'value': 'Workforce'},
                {'label': 'Monthly Wage', 'value': 'Monthly Wage'}
            ],
            value=default_data_type,
            labelStyle={'display': 'inline-block'}
        ), width=12)
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(
            dcc.Loading(
                id="loading-line-chart",
                type="default",
                children=[
                    dcc.Graph(id='line-chart')
                ],
                overlay_style={"visibility":"visible", "opacity": .5, "backgroundColor": "white"},
                custom_spinner=html.H2(["Loading Chart", dbc.Spinner(color="warning", type="grow")]),
            ),
            width=12
        )
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(html.P("*Monthly Wage is the average in Mexican Pesos.", className="text-center")),
    ]),

    # Workforce Map Analysis Section
    html.Br(),
    dbc.Row([
        dbc.Col(html.H5("Workforce Map Analysis", className="text-center")),
    ]),
    dbc.Row([
        dbc.Col(html.P("This map visualizes the total workforce or average monthly wage by municipality for the selected occupation and year.", className="text-center")),
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(dcc.Dropdown(
            id='map-filter-dropdown',
            placeholder="Select Occupation",
            options=[{'label': occ, 'value': occ} for occ in agg_data['Occupation'].unique()],
            value=default_occupation
        ), width=12)
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(dcc.RadioItems(
            id='workforce-map-data-type',
            options=[
                {'label': 'Workforce', 'value': 'Workforce'},
                {'label': 'Monthly Wage', 'value': 'Monthly Wage'}
            ],
            value=default_data_type,
            labelStyle={'display': 'inline-block'}
        ), width=12)
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(dcc.Slider(
            id='map-year-slider',
            min=workforce_data['Year'].min(),
            max=workforce_data['Year'].max(),
            step=1,
            value=2024,
            marks={int(year): str(year) for year in workforce_data['Year'].unique()}  # Ensure years are integers
        ), width=12)
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(
            dcc.Loading(
                id="loading-workforce-map",
                type="default",
                children=[
                    html.Iframe(id='workforce-map', width='100%', height='800')
                ],
                overlay_style={"visibility":"visible", "opacity": .5, "backgroundColor": "white"},
                custom_spinner=html.H2(["Loading Map", dbc.Spinner(color="warning", type="grow")]),
            ),
            width=12
        )
    ]),
    html.Br(),
    html.Hr(),
    html.Br(),

    # Sectoral Data Section
    html.Br(),
    dbc.Row([
        dbc.Col(html.H2("Sectoral Data", className="text-center")),
    ]),
    dbc.Row([
        dbc.Col(html.P("This section visualizes the number of electronics and semiconductor companies and employees per state.", className="text-center")),
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(dcc.RadioItems(
            id='sectoral-data-type',
            options=[
                {'label': 'Number of Companies', 'value': 'Companies'},
                {'label': 'Number of Employees', 'value': 'Number of Employees Midpoint'}
            ],
            value='Companies',
            labelStyle={'display': 'inline-block'}
        ), width=12)
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(
            dcc.Loading(
                id="loading-sectoral-map",
                type="default",
                children=[
                    html.Iframe(id='sectoral-map', width='100%', height='800')
                ],
                overlay_style={"visibility":"visible", "opacity": .5, "backgroundColor": "white"},
                custom_spinner=html.H2(["Loading Map", dbc.Spinner(color="warning", type="grow")]),
            ),
            width=12
        )
    ]),
    dcc.Location(id="url", refresh=False),
    html.Div(
            [
                html.Div(
                    id="sci",
                    children=[
                        html.H1(
                            "Supply Chain Integration", className="text-center mb-4"
                        ),
                        html.H2(
                            "International Export Sales", className="text-center mb-4"
                        ),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        html.Label(
                                            "Select a Year", className="text-white"
                                        ),
                                        dcc.Dropdown(
                                            id="year-dropdown-sci",
                                            options=[
                                                {"label": year, "value": year}
                                                for year in df_sci[
                                                    "Year"
                                                ].cat.categories
                                            ],
                                            value=df_sci["Year"].min(),
                                            className="mb-4",
                                            style={
                                                "backgroundColor": "#333",
                                                "color": "#fff",
                                            },
                                        ),
                                        html.Div(
                                            id="selected-year-sci",
                                            className="text-white mt-2",
                                        ),
                                    ],
                                    width=4,
                                ),
                                dbc.Col(
                                    [
                                        html.Label(
                                            "Select a Category", className="text-white"
                                        ),
                                        dcc.Dropdown(
                                            id="category-dropdown-sci",
                                            options=[
                                                {
                                                    "label": "Trade Value",
                                                    "value": "Trade Value",
                                                },
                                                {"label": "Share", "value": "Share"},
                                            ],
                                            value="Trade Value",
                                            className="mb-4",
                                            style={
                                                "backgroundColor": "#333",
                                                "color": "#fff",
                                            },
                                        ),
                                        html.Div(
                                            id="selected-category-sci",
                                            className="text-white mt-2",
                                        ),
                                    ],
                                    width=4,
                                ),
                                dbc.Col(
                                    [
                                        html.Label(
                                            "Select an Industry", className="text-white"
                                        ),
                                        dcc.Dropdown(
                                            id="industry-dropdown-sci",
                                            options=[
                                                {"label": industry, "value": industry}
                                                for industry in df_sci[
                                                    "Industry"
                                                ].unique()
                                            ],
                                            value=df_sci["Industry"].unique()[0],
                                            className="mb-4",
                                            style={
                                                "backgroundColor": "#333",
                                                "color": "#fff",
                                            },
                                        ),
                                        html.Div(
                                            id="selected-industry-sci",
                                            className="text-white mt-2",
                                        ),
                                    ],
                                    width=4,
                                ),
                            ],
                            className="mt-3 mb-3",
                        ),
                        
                        dbc.Row([dbc.Col([dcc.Graph(id="line-chart-sci")], width=12)]),
                        dbc.Tabs(
                            [
                                dbc.Tab(label="Bar Chart", tab_id="bar-tab-sci"),
                                dbc.Tab(label="Pie Chart", tab_id="pie-tab-sci"),
                            ],
                            id="tabs-sci",
                            active_tab="bar-tab-sci",
                            className="mb-3",
                        ),
                        dbc.Row(
                            [
                                dbc.Col([dcc.Graph(id="bar-pie-chart-sci")], width=12),
                            ]
                        ),
                        
                        
                    ],

                ),
                html.Div([
                    html.H2("Production Indicators Census", className="text-center mb-4"),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Select Dataset:", className="text-white"),
                            dcc.Dropdown(
                                id='dataset-dropdown',
                                options=[{'label': k, 'value': k} for k in datasets.keys()],
                                value='Auto Parts',
                                style={'backgroundColor': '#333', 'color': '#fff'},
                            )
                        ], width=4),
                        dbc.Col([
                            html.Label("Select Metric:", className="text-white"),
                            dcc.Dropdown(
                                id='metric-dropdown',
                                options=[
                                    {'label': 'Total Sales Value (millions of pesos)', 'value': 'Total Sales Value (millions of pesos)'},
                                    {'label': 'Total gross production (millions of pesos)', 'value': 'Total gross production (millions of pesos)'},
                                    {'label': 'Gross census added value (millions of pesos)', 'value': 'Gross census added value (millions of pesos)'}
                                ],
                                value='Total Sales Value (millions of pesos)',
                                style={'backgroundColor': '#333', 'color': '#fff'},
                            )
                        ], width=4)
                    ], className="mb-4"),
                    dbc.Row([
                        dbc.Col([dcc.Graph(id='line-chart-production')], width=12)
                    ]),
                    html.H3("State Maps", className="text-center mt-4 mb-4"),
                    dbc.Row([
                        dbc.Col([
                            dcc.RadioItems(
                                id='state-map-radio',
                                options=[
                                    {'label': 'Auto Parts and Accessories', 'value': 'Auto Parts and Accessories'},
                                    {'label': 'Electrical, Electronic Equipment', 'value': 'Electrical, Electronic Equipment'},
                                    {'label': 'Medical Sciences Appliances', 'value': 'Medical Sciences Appliances'},
                                    {'label': 'Motor Passenger Vehicles', 'value': 'Motor Passenger Vehicles'}
                                ],
                                value='Auto Parts and Accessories',
                                labelStyle={'display': 'block', 'margin-bottom': '10px'},
                                className="text-white"
                            )
                        ], width=12)
                    ]),
                    dbc.Row([
                        dbc.Col([
                            html.Iframe(id='state-map-iframe', srcDoc="", width='100%', height='600')
                        ], width=12)
                    ]),
                    html.H3("Municipality Maps", className="text-center mt-4 mb-4"),
                    dbc.Row([
                        dbc.Col([
                            dcc.RadioItems(
                                id='municipio-map-radio',
                                options=[
                                    {'label': 'Auto Parts and Accessories', 'value': 'Auto Parts and Accessories'},
                                    {'label': 'Electrical, Electronic Equipment', 'value': 'Electrical, Electronic Equipment'},
                                    {'label': 'Medical Sciences Appliances', 'value': 'Medical Sciences Appliances'},
                                    {'label': 'Motor Passenger Vehicles', 'value': 'Motor Passenger Vehicles'}
                                ],
                                value='Auto Parts and Accessories',
                                labelStyle={'display': 'block', 'margin-bottom': '10px'},
                                className="text-white"
                            )
                        ], width=12)
                    ]),
                    dbc.Row([
                        dbc.Col([
                            html.Iframe(id='municipio-map-iframe', srcDoc="", width='100%', height='600')
                        ], width=12)
                    ])
                ]),
                html.Div(
                    id="estate-water",
                    children=[
                        html.H2(
                            "Industrial Real Estate Prices",
                            className="text-center mb-4",
                        ),
                        dbc.Row(
                            [dbc.Col([dcc.Graph(id="bar-chart-real-estate")], width=12)]
                        ),
                        html.H2(
                            "Industrial Water Prices", className="text-center mb-4"
                        ),
                        dbc.Row(
                            [dbc.Col([dcc.Graph(id="line-chart-water")], width=12)]
                        ),
                    ],
                ),
                html.Div(
                    id="edu",
                    children=[
                        html.H2(
                            "Labor and Talent Analysis", className="text-center mb-4"
                        ),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dcc.RadioItems(
                                            id="category-radio-edu",
                                            options=[
                                                {
                                                    "label": "Engineering Graduates",
                                                    "value": "Engineering Graduates",
                                                },
                                                {
                                                    "label": "STEM Graduates",
                                                    "value": "STEM Graduates",
                                                },
                                            ],
                                            value="Engineering Graduates",
                                            labelStyle={"display": "block"},
                                        ),
                                        html.Div(
                                            id="selected-category-edu",
                                            className="text-white mt-2",
                                        ),
                                    ],
                                    width=4,
                                ),
                                dbc.Col(
                                    [
                                        html.Label(
                                            "Select a Year", className="text-white"
                                        ),
                                        dcc.Dropdown(
                                            id="year-dropdown-edu",
                                            options=[
                                                {"label": year, "value": year}
                                                for year in df_edu[
                                                    "Year"
                                                ].cat.categories
                                            ],
                                            value=df_edu["Year"].min(),
                                            className="mb-4",
                                            style={
                                                "backgroundColor": "#333",
                                                "color": "#fff",
                                            },
                                        ),
                                    ],
                                    width=4,
                                ),
                            ],
                            className="mt-3 mb-3",
                        ),
                        dbc.Tabs(
                            [
                                dbc.Tab(
                                    label="Line Chart",
                                    tab_id="line-tab-edu",
                                    children=[
                                        dbc.Row(
                                            [
                                                dbc.Col(
                                                    [dcc.Graph(id="line-chart-edu")],
                                                    width=12,
                                                )
                                            ]
                                        )
                                    ],
                                ),
                                dbc.Tab(
                                    label="Bar Chart",
                                    tab_id="bar-tab-edu",
                                    children=[
                                        dbc.Row(
                                            [
                                                dbc.Col(
                                                    [dcc.Graph(id="bar-chart-edu")],
                                                    width=12,
                                                )
                                            ]
                                        )
                                    ],
                                ),
                            ],
                            id="tabs-edu",
                            active_tab="line-tab-edu",
                        ),
                    ],
                ),
                ],
            ),

    # Radar Chart Section
    html.Hr(),
    html.Br(),
    dbc.Row([
        dbc.Col(html.H2("Radar Chart Overview", className="text-center")),
    ]),
    dbc.Row([
        dbc.Col(html.P("This radar chart provides a comparison of the total workforce in 2024 across different states along with the economic complexity and electronic government metrics.", className="text-center")),
    ]),
    dbc.Row([
        dbc.Col(
            dcc.Loading(
                id="loading-radar-chart",
                type="default",
                children=[
                    dcc.Graph(id='radar-chart')
                ],
                overlay_style={"visibility":"visible", "opacity": .5, "backgroundColor": "white"},
                custom_spinner=html.H2(["Streaming Data", dbc.Spinner(color="warning", type="grow")]),
            ),
            width=12
        )
    ]),

    # Distance Calculation Section
    html.Hr(),
    html.Br(),
    dbc.Row([
    dbc.Col(html.H2("Distance Calculation", className="text-center")),
    ]),
    dbc.Row([
        dbc.Col(html.P("Select two points to calculate the driving distance and time between them.", className="text-center")),
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(dcc.Dropdown(
            id='origin-dropdown',
            options=dropdown_options,
            placeholder="Select Origin"
        ), width=6),
        dbc.Col(dcc.Dropdown(
            id='destination-dropdown',
            options=dropdown_options,
            placeholder="Select Destination"
        ), width=6),
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(dbc.Button("Calculate Distance", id='calculate-distance-btn', color="primary", className="mr-1")),
    ]),
    html.Br(),
    dbc.Row([
        dbc.Col(html.Div(id='distance-output', className="text-center")),
    ]),
    dbc.Row([
        dbc.Col(
            dcc.Loading(
                id="loading-distance-map",
                type="default",
                children=[
                    html.Iframe(id='distance-map', width='100%', height='800')
                ],
                overlay_style={"visibility":"visible", "opacity": .5, "backgroundColor": "white"},
                    custom_spinner=html.H2(["Calculating Distance", dbc.Spinner(color="warning", type="grow")]),
            )
        )
    ]),
    html.Br(),


    # Offcanvas Component
    html.Br(),
    offcanvas,

    # Footer
    html.Hr(),
    html.Footer("© 2024 AccessBridge LLC. All rights reserved.", className="text-center", style={"margin-top": "20px"}),
    html.Br()
])





# Callbacks
@app.callback(
    Output('select-view', 'style'),
    [Input('select-sub-category', 'value')]
)
def update_view_visibility(sub_category):
    if sub_category == 'economic_complexity':
        return {'display': 'block'}
    return {'display': 'none'}



# Callback to update the folium map based on filter selection
@app.callback(
    Output('folium-map', 'srcDoc'),
    [Input('select-state', 'value'),
     Input('select-data-category', 'value')]
)
def update_folium_map(selected_state, data_category):
    if not data_category:
        data_category = 'economic_complexity'
    
    if selected_state:
        state_data = state_geo[state_geo['NOMBRE'] == selected_state]
        if not state_data.empty:
            center = [state_data.geometry.centroid.y.values[0], state_data.geometry.centroid.x.values[0]]
            zoom_start = 7  # Adjust zoom level as needed
        else:
            center = [19.432608, -99.133209]
            zoom_start = 5
    else:
        center = [19.432608, -99.133209]
        zoom_start = 5

    file_path = create_folium_map(state_geo, muni_geo, data_category, 'maps', center=center, zoom_start=zoom_start)
    with open(file_path, 'r') as f:
        src_doc = f.read()
    return src_doc



@app.callback(
    Output('radar-chart', 'figure'),
    [Input('select-group', 'value'),
     Input('select-sub-category', 'value'),
     Input('select-state-2', 'value')]
)
def update_radar_chart(selected_group, sub_category, selected_state):
    eci_state_data = muni_geo[['NOM_ENT', 'CVEGEO']].merge(eci_df, left_on='CVEGEO', right_on='mun_id', how='left')

    municipality_count = eci_state_data.groupby('NOM_ENT')['CVEGEO'].count().reset_index()
    municipality_count.columns = ['NOM_ENT', 'MunicipalityCount']
    eci_state_avg = eci_state_data.groupby('NOM_ENT')['ECI'].mean().reset_index()
    eci_state_avg = eci_state_avg.merge(municipality_count, on='NOM_ENT')
    eci_state_avg['PenalizedECI'] = eci_state_avg['ECI'] * eci_state_avg['MunicipalityCount']
    min_val = eci_state_avg['PenalizedECI'].min()
    max_val = eci_state_avg['PenalizedECI'].max()
    eci_state_avg['Penalized_Normalized_ECI'] = (eci_state_avg['PenalizedECI']-min_val) / (max_val - min_val) *100

    #Normalized Electronic Gov
    gobierno_state_data = gobierno_df_latest[gobierno_df_latest['Year'] == latest_year]
    max_gob = gobierno_state_data["Percent of Bureacracy Done via Internet"].max()
    gobierno_state_data["Normalized_Percent_of_Bureacracy_Done_via_Internet"] = gobierno_state_data["Percent of Bureacracy Done via Internet"] / max_gob * 100

    # Merge workforce data for 2024
    workforce_2024 = workforce_data[workforce_data['Year'] == 2024].groupby('State', as_index=False)['Workforce'].sum()

    merged_data = pd.merge(eci_state_avg, gobierno_state_data, left_on='NOM_ENT', right_on='State', how='outer')
    merged_data = pd.merge(merged_data, workforce_2024, left_on='NOM_ENT', right_on='State', how='outer')

        # Merge sectoral data for companies and employees
    sectoral_state_data = sectoral_data.groupby('State', as_index=False)[['Companies', 'Number of Employees Midpoint']].sum()
    merged_data = pd.merge(merged_data, sectoral_state_data, left_on='NOM_ENT', right_on='State', how='outer')

        # Normalize Workforce
    max_workforce = merged_data['Workforce'].max()
    merged_data['NormalizedWorkforce'] = merged_data['Workforce'] / max_workforce * 100

        # Normalize Companies
    max_companies = merged_data['Companies'].max()
    merged_data['NormalizedCompanies'] = merged_data['Companies'] / max_companies * 100

        # Normalize Number of Employees Midpoint
    max_employees = merged_data['Number of Employees Midpoint'].max()
    merged_data['NormalizedEmployees'] = merged_data['Number of Employees Midpoint'] / max_employees * 100

    return create_radar_chart(merged_data)



# Callback to update the category chart based on filter selection
@app.callback(
    Output('category-chart', 'figure'),
    [Input('select-sub-category', 'value'),
     Input('select-state-2', 'value')]
)
def update_category_chart(sub_category, selected_state):
    if not sub_category:
        sub_category = 'gobierno_electronico'
    
    if sub_category == 'economic_complexity':
        # Get state names from municipal shapefile and merge with ECI data
        eci_state_data = muni_geo[['NOM_ENT', 'CVEGEO']].merge(eci_df, left_on='CVEGEO', right_on='mun_id', how='left')
        
        if selected_state:
            eci_state_data = eci_state_data[eci_state_data['NOM_ENT'] == selected_state]
        
        # Calculate the number of municipalities per state
        municipality_count = eci_state_data.groupby('NOM_ENT')['CVEGEO'].count().reset_index()
        municipality_count.columns = ['NOM_ENT', 'MunicipalityCount']
        
        # Merge the municipality count with ECI data
        eci_state_avg = eci_state_data.groupby('NOM_ENT')['ECI'].mean().reset_index()
        eci_state_avg = eci_state_avg.merge(municipality_count, on='NOM_ENT')
        
        # Apply penalty factor (e.g., multiply by municipality count)
        eci_state_avg['PenalizedECI'] = eci_state_avg['ECI'] * eci_state_avg['MunicipalityCount']
        
        # Normalize the PenalizedECI using min-max normalization
        min_val = eci_state_avg['PenalizedECI'].min()
        max_val = eci_state_avg['PenalizedECI'].max()
        eci_state_avg['NormalizedPenalizedECI'] = (eci_state_avg['PenalizedECI'] - min_val) / (max_val - min_val)
        
        # Sort by normalized penalized ECI
        eci_state_avg = eci_state_avg.sort_values(by='NormalizedPenalizedECI', ascending=False)
        
        fig = px.bar(eci_state_avg, x='NOM_ENT', y='NormalizedPenalizedECI', title='Normalized Penalized Economic Complexity Index by State', template='plotly_dark')
        return fig
    elif sub_category == 'gobierno_electronico':
        gobierno_data = gobierno_df_latest
        if selected_state:
            gobierno_data = gobierno_data[gobierno_data['State'] == selected_state]
        
        fig = px.bar(gobierno_data, x='State', y='Percent of Bureacracy Done via Internet', title='Gobierno Electronico Index by State', template='plotly_dark')
        return fig
    return go.Figure()


# Callback to update the description
@app.callback(
    Output('chart-description', 'children'),
    [Input('select-sub-category', 'value')]
)
def update_description(selected_sub_category):
    if selected_sub_category == 'economic_complexity':
        return ("The Penalized Economic Complexity Index (ECI) is calculated by multiplying the average ECI by the number of municipalities, "
                "and then applying min-max normalization. This penalizes states with fewer municipalities to ensure a fair comparison.")
    elif selected_sub_category == 'gobierno_electronico':
        return "The chart shows the percentage of bureaucracy done via internet over the years for the selected state."
    return ""


# Callback to synchronize state dropdowns
@app.callback(
    Output('select-state', 'value'),
    Output('select-state-2', 'value'),
    [Input('select-state', 'value'),
     Input('select-state-2', 'value')]
)
def sync_state_dropdowns(state1, state2):
    ctx = dash.callback_context
    if not ctx.triggered:
        return state1, state1
    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
    if trigger_id == 'select-state':
        return state1, state1
    else:
        return state2, state2


# Callback to update sub-category options based on the selected group
@app.callback(
    Output('select-sub-category', 'options'),
    [Input('select-group', 'value')]
)
def update_sub_category_options(group):
    if group == 'macroeconomic':
        return [{'label': 'Economic Complexity', 'value': 'economic_complexity'}]
    elif group == 'bureaucracy':
        return [{'label': 'Electronic Government', 'value': 'gobierno_electronico'}]
    return []



# Offcanvas toggle callback
@app.callback(
    Output("offcanvas-scrollable", "is_open"),
    Input("open-offcanvas-scrollable", "n_clicks"),
    State("offcanvas-scrollable", "is_open"),
)
def toggle_offcanvas_scrollable(n1, is_open):
    if n1:
        return not is_open
    return is_open

# Callback to update the line chart based on filter selection
@app.callback(
    Output('line-chart', 'figure'),
    [Input('filter-dropdown', 'value'),
     Input('line-chart-data-type', 'value')]
)
def update_line_chart(filter_value, data_type):
    if filter_value:
        filtered_data = agg_data[agg_data['Occupation'] == filter_value]

        if data_type == 'Workforce':
            fig = px.line(filtered_data, x='Year', y='Workforce', color='State', markers=True, title=f'Workforce Over Years for {filter_value} Occupation')
        else:
            fig = px.line(filtered_data, x='Year', y='Monthly Wage', color='State', markers=True, title=f'Monthly Wage Over Years for {filter_value} Occupation')

        fig.update_layout(template='plotly_dark')
        return fig
    else:
        return go.Figure()


# Callback to update the workforce map based on filter selection
@app.callback(
    Output('workforce-map', 'srcDoc'),
    [Input('map-filter-dropdown', 'value'),
     Input('workforce-map-data-type', 'value'),
     Input('map-year-slider', 'value')]
)
def update_workforce_map(occupation, data_type, year):
    output_directory = os.path.join('maps', 'workforce_maps')
    file_path = create_workforce_map(occupation, data_type, year, muni_geo, state_geo, workforce_data, output_directory)
    with open(file_path, 'r') as f:
        src_doc = f.read()
    return src_doc

@app.callback(
    [Output('distance-output', 'children'),
     Output('distance-map', 'srcDoc')],
    [Input('calculate-distance-btn', 'n_clicks')],
    [State('origin-dropdown', 'value'),
     State('destination-dropdown', 'value')]
)
def update_distance_map(n_clicks, origin, destination):
    print(f"Button clicked {n_clicks} times")
    print(f"Origin: {origin}")
    print(f"Destination: {destination}")
    
    if not n_clicks or not origin or not destination:
        return "", ""

    origin_name, origin_lat, origin_lon = origin.rsplit(', ', 2)
    destination_name, destination_lat, destination_lon = destination.rsplit(', ', 2)

    print(f"Parsed Origin: {origin_name}, {origin_lat}, {origin_lon}")
    print(f"Parsed Destination: {destination_name}, {destination_lat}, {destination_lon}")

    origin_coords = f"{origin_lat},{origin_lon}"
    destination_coords = f"{destination_lat},{destination_lon}"

    distance, duration = get_distance_duration(origin_coords, destination_coords, GOOGLE_API_KEY)
    print(f"Distance: {distance}, Duration: {duration}")
    
    if not distance or not duration:
        return "Error calculating distance. Please try again.", ""

    # Create a map with the two locations
    m = folium.Map(location=[(float(origin_lat) + float(destination_lat)) / 2, (float(origin_lon) + float(destination_lon)) / 2], zoom_start=5)

    folium.Marker(location=[float(origin_lat), float(origin_lon)], popup=origin_name).add_to(m)
    folium.Marker(location=[float(destination_lat), float(destination_lon)], popup=destination_name).add_to(m)

    # Add the polyline between the points
    folium.PolyLine(locations=[[float(origin_lat), float(origin_lon)], [float(destination_lat), float(destination_lon)]], color="blue").add_to(m)

    file_path = 'maps/distance_map.html'
    m.save(file_path)

    with open(file_path, 'r') as f:
        src_doc = f.read()

    return f"Distance: {distance}, Duration: {duration}", src_doc


@app.callback(
    Output('sectoral-map', 'srcDoc'),
    [Input('sectoral-data-type', 'value')]
)
def update_sectoral_map(data_type):
    output_directory = os.path.join('maps', 'sectoral_maps')
    file_name = f"{data_type}.html"
    file_path = os.path.join(output_directory, file_name)

    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            src_doc = f.read()
    else:
        file_path = create_sectoral_map(state_geo, sectoral_data, data_type, output_directory)
        with open(file_path, 'r') as f:
            src_doc = f.read()

    return src_doc

# Define callbacks
@app.callback(
    [
        Output("line-chart-sci", "figure"),
        Output("bar-pie-chart-sci", "figure"),
        Output("selected-year-sci", "children"),
        Output("selected-category-sci", "children"),
        Output("selected-industry-sci", "children"),
    ],
    [
        Input("year-dropdown-sci", "value"),
        Input("category-dropdown-sci", "value"),
        Input("industry-dropdown-sci", "value"),
        Input("tabs-sci", "active_tab"),
    ],
)
def update_sci_visuals(selected_year, category, industry, active_tab):
    filtered_df = df_sci[
        (df_sci["Year"] == selected_year) & (df_sci["Industry"] == industry)
    ]

    line_chart = px.line(
        df_sci[df_sci["Industry"] == industry],
        x="Year",
        y=category,
        color="State",
        title=f"{category} over Years for {industry}",
        category_orders={"Year": [str(year) for year in range(2013, 2024)]},
        template="plotly_dark",
    )

    if active_tab == "bar-tab-sci":
        bar_pie_chart = px.bar(
            filtered_df,
            x="State",
            y=category,
            title=f"{category} in {selected_year} for {industry}",
            template="plotly_dark",
        )
    elif active_tab == "pie-tab-sci":
        bar_pie_chart = px.pie(
            filtered_df,
            names="State",
            values=category,
            title=f"{category} distribution in {selected_year} for {industry}",
            template="plotly_dark",
        )

    selected_year_text = (
        f"Selected Year: {selected_year}" if selected_year else "No year selected"
    )
    selected_category_text = f"Selected Category: {category}"
    selected_industry_text = f"Selected Industry: {industry}"

    return (
        line_chart,
        bar_pie_chart,
        selected_year_text,
        selected_category_text,
        selected_industry_text,
    )


@app.callback(
    [Output("bar-chart-real-estate", "figure"), Output("line-chart-water", "figure")],
    [
        Input("tabs-edu", "active_tab"),
    ],
)
def update_charts(active_tab):

    df_estate_melted = df_estate.melt(
        id_vars=["Municipality", "Original Vacant"],
        value_vars=["Vacant", "Vacancy (%)", "Average Rent Price (USD)"],
        var_name="Metric",
        value_name="Value",
    )

    bar_chart = px.bar(
        df_estate_melted,
        x="Value",
        y="Municipality",
        color="Metric",
        barmode="group",
        title="Industrial Real Estate Prices",
        template="plotly_dark",
        labels={"Value": "Value", "Municipality": "Municipality"},
        hover_data={"Original Vacant": True},
        height=900,
    )

    line_chart = px.line(
        df_water,
        x="Year",
        y="usoindustrial",
        color="ciudad",
        title="Industrial Water Usage over Years by City",
        template="plotly_dark",
        height=600,
    )
    line_chart.update_xaxes(type="category")

    return bar_chart, line_chart


@app.callback(
    [
        Output("line-chart-edu", "figure"),
        Output("bar-chart-edu", "figure"),
        Output("selected-category-edu", "children"),
    ],
    [
        Input("category-radio-edu", "value"),
        Input("year-dropdown-edu", "value"),
        Input("tabs-edu", "active_tab"),
    ],
)
def update_edu_visuals(category, selected_year, active_tab):
    filtered_df = df_edu[df_edu["Category"] == category]
    filtered_df_bar = filtered_df[filtered_df["Year"] == selected_year]

    line_chart = px.line(
        filtered_df,
        x="Year",
        y="Egresados Total",
        color="State",
        title=f"{category} over Years",
        template="plotly_dark",
    )
    line_chart.update_xaxes(type="category")

    bar_chart = px.bar(
        filtered_df_bar,
        x="State",
        y="Egresados Total",
        title=f"{category} by State in {selected_year}",
        template="plotly_dark",
    )

    selected_category_text = f"Selected Category: {category}"

    return line_chart, bar_chart, selected_category_text

@app.callback(
    Output('line-chart-production', 'figure'),
    [Input('dataset-dropdown', 'value'),
     Input('metric-dropdown', 'value')]
)
def update_graph(selected_dataset, selected_metric):
    df = datasets[selected_dataset]
    df = df[(df['Entidad'] != 'Total Nacional') & (df[selected_metric].notna())]
    
    fig = px.line(df, x='Año Censal', y=selected_metric, color='Entidad',
                  title=f'{selected_dataset}: {selected_metric}',
                  labels={'Año Censal': 'Year', selected_metric: 'Value'},
                  template="plotly_dark")
    
    fig.update_xaxes(tickvals=[2008, 2013, 2018],  
                     ticktext=['2008', '2013', '2018'],  
                     title_text='Year',  
                     title_font=dict(size=18),  
                     gridcolor='#3C3C3C')  
    
    fig.update_layout(  
        legend=dict(title=dict(text="State")),  
        yaxis=dict(title_font=dict(size=18), gridcolor='#3C3C3C')  
    )  
    
    return fig

@app.callback(
    [Output('state-map-iframe', 'srcDoc'),
     Output('municipio-map-iframe', 'srcDoc')],
    [Input('state-map-radio', 'value'),
     Input('municipio-map-radio', 'value')]
)
def update_maps(state_map_selection, municipio_map_selection):
    state_map_file = f'map/2018Total SAIC_Exporta_{state_map_selection}.html'
    municipio_map_file = f'map/2018municipal-SAIC_Exporta_{municipio_map_selection}.html'
    
    try:
        with open(state_map_file, 'r') as f:
            state_map_html = f.read()
        
        with open(municipio_map_file, 'r') as f:
            municipio_map_html = f.read()
        
        return state_map_html, municipio_map_html
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return "File not found", "File not found"


@app.callback(Output("url", "pathname"), [Input("url", "hash")])
def update_page_content(hash_value):
    if hash_value:
        return hash_value
    return "/"


if __name__ == '__main__':
    app.run_server(debug=True)
