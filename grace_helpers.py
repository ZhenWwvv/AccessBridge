import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px
import os
import json
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from branca.element import MacroElement
from branca.element import Template as JinjaTemplate

# Load the required data
def load_data(directory, file):
    if file.endswith(".csv"):
        return pd.read_csv(os.path.join(directory, file))
    elif file.endswith(".xlsx"):
        return pd.read_excel(os.path.join(directory, file))
    else:
        raise ValueError("Unsupported file format")
    


def rename_columns(finename):
	df = pd.read_excel(finename)
	df.columns = df.columns.str.replace(r'^A\d{3}A\s*', '', regex=True)
	df = df.rename(columns={'Total de ingresos (millones de pesos)': 'Total Sales Value (millions of pesos)', 
		'Producción bruta total (millones de pesos)': 'Total gross production (millions of pesos)', 
		'Valor agregado censal bruto (millones de pesos)': 'Gross census added value (millions of pesos)'})

	df= df[df['Entidad'] != '00 Total Nacional'] 
	# print(df.columns)
	return df


def creat_state_map(finename):
	# geojson file
	with open('mx_states.geojson', 'r', encoding='utf-8') as f:
	    geojson_data = json.load(f)

	# get state_codes
	valid_state_codes = set(feature['properties']['state_code'] for feature in geojson_data['features'])
	excel_file ='data/'+finename+'.xlsx'
	df=rename_columns(excel_file)
	df = df[df['Entidad'].str.len() >= 1]
	df = df[df['Año Censal'] == 2018]
	
	# Clean the data and make sure the first two characters of the "Entidad" field are the state_code in the geojson data.
	df['state_code'] = df['Entidad'].apply(lambda x: x.split()[0].zfill(2))

	# Only keep state_codes that exist in geojson
	df = df[df['state_code'].isin(valid_state_codes)]

	# Define selectable data columns
	data_columns = [
	    'Total Sales Value (millions of pesos)',
	    'Total gross production (millions of pesos)',
	    'Gross census added value (millions of pesos)',
	]

	# Creating the initial map
	m = folium.Map(location=[23.634501, -102.552784], zoom_start=5)

	# Create a custom HTML template that contains the drop-down box and map container
	template = """
	{% macro html(this, kwargs) %}
	<!DOCTYPE html>
	<html>
	<head>
	    <meta charset="utf-8">
	    <meta name="viewport" content="width=device-width, initial-scale=1.0">
	    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.js"></script>
	    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.css" />
	    <script src="https://cdnjs.cloudflare.com/ajax/libs/chroma-js/2.1.0/chroma.min.js"></script>
	    <style>
	        #map { height: 100vh; width: 100%; }
	        .info {
	            padding: 6px 8px;
	            font: 14px/16px Arial, Helvetica, sans-serif;
	            background: white;
	            background: rgba(255,255,255,0.8);
	            box-shadow: 0 0 15px rgba(0,0,0,0.2);
	            border-radius: 5px;
	        }
	        .info h4 { margin: 0 0 5px; color: #777; }
	        .legend {
	            line-height: 18px;
	            color: #555;
	        }
	        .legend i {
	            width: 18px;
	            height: 18px;
	            float: left;
	            margin-right: 8px;
	            opacity: 0.7;
	        }
	        .custom-tooltip {
	            background-color: white;
	            border: 1px solid #ccc;
	            padding: 5px;
	            font-size: 12px;
	        }
	    </style>
	</head>
	<body>
	    <div style="position: fixed; top: 10px; right: 10px; z-index:9999; font-size:14px;">
	        <select id="data-selector" style="width: 300px;">
	            {% for option in this.data_columns %}
	            <option value="{{ option }}">{{ option }}</option>
	            {% endfor %}
	        </select>
	    </div>
	    <div id="map"></div>
	    <script>
	        var dataColumns = {{ this.data_columns|tojson }};
	        var geojsonData = {{ this.geojson_data|tojson }};
	        var csvData = {{ this.csv_data|tojson }};
	        var map;
	        var currentLayer;
	        var legend;
	        
	        function createMap(selectedColumn) {
	            console.log("Creating map with selected column:", selectedColumn);
	            
	            if (!map) {
	                map = L.map('map').setView([23.634501, -102.552784], 5);
	                L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
	                    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
	                }).addTo(map);
	            } else {
	                if (currentLayer) {
	                    map.removeLayer(currentLayer);
	                }
	                if (legend) {
	                    map.removeControl(legend);
	                }
	            }
	            
	            var data = csvData.filter(function(row) {
	                return row[selectedColumn] !== null && row[selectedColumn] !== undefined && !isNaN(row[selectedColumn]);
	            });
	            
	            console.log("Filtered data:", data);
	            
	            var values = data.map(function(row) { return row[selectedColumn]; });
	            var minValue = Math.min.apply(null, values);
	            var maxValue = Math.max.apply(null, values);
	            
	            var colorScale = chroma.scale(['#EDF8FB', '#BFD3E6', '#9EBCDA', '#8C96C6', '#8856A7', '#810F7C'])
	                .domain([minValue, maxValue]);
	            
	            function getColor(value) {
	                return value !== null && !isNaN(value) ? colorScale(value).hex() : '#808080';
	            }
	            
	            function style(feature) {
	                var stateCode = feature.properties.state_code;
	                var stateData = data.find(function(row) {
	                    return row.state_code === stateCode;
	                });
	                var value = stateData ? stateData[selectedColumn] : null;
	                
	                return {
	                    fillColor: getColor(value),
	                    weight: 2,
	                    opacity: 1,
	                    color: 'white',
	                    fillOpacity: 0.7
	                };
	            }
	            
	            currentLayer = L.geoJSON(geojsonData, {
	                style: style,
	                onEachFeature: function(feature, layer) {
	                    var stateCode = feature.properties.state_code;
	                    var stateData = data.find(function(row) {
	                        return row.state_code === stateCode;
	                    });
	                    var value = stateData ? stateData[selectedColumn] : 'No data';
	                    var stateName = stateData ? stateData.Entidad.split(' ').slice(1).join(' ') : feature.properties.state_name;
	                    layer.bindTooltip('State: ' + stateName + '<br>' + selectedColumn + ': ' + value, {
	                        permanent: false,
	                        direction: 'center',
	                        className: 'custom-tooltip'
	                    });
	                }
	            }).addTo(map);
	            
	            // Add legend
	            legend = L.control({position: 'bottomright'});
	            legend.onAdd = function (map) {
	                var div = L.DomUtil.create('div', 'info legend');
	                var grades = chroma.limits(values, 'q', 6);
	                var labels = [];
	                
	                div.innerHTML += '<h4>' + selectedColumn + '</h4>';
	                
	                for (var i = 0; i < grades.length; i++) {
	                    var from = grades[i];
	                    var to = grades[i + 1];
	                    
	                    labels.push(
	                        '<i style="background:' + getColor(from + 0.000001) + '"></i> ' +
	                        from.toFixed(2) + (to ? '&ndash;' + to.toFixed(2) : '+'));
	                }
	                
	                div.innerHTML += labels.join('<br>');
	                return div;
	            };
	            legend.addTo(map);
	        }
	        
	        document.addEventListener('DOMContentLoaded', function() {
	            var dataSelector = document.getElementById('data-selector');
	            createMap(dataSelector.value);
	            
	            dataSelector.addEventListener('change', function() {
	                console.log("Dropdown value changed to:", this.value);
	                createMap(this.value);
	            });
	        });
	    </script>
	</body>
	</html>
	{% endmacro %}
	"""

	# Creating a custom MacroElement
	class MapSelector(MacroElement):
	    def __init__(self, data_columns, geojson_data, csv_data):
	        super(MapSelector, self).__init__()
	        self._template = JinjaTemplate(template)
	        self.data_columns = data_columns
	        self.geojson_data = geojson_data
	        self.csv_data = csv_data.to_dict('records')

	# Add a custom MapSelector to the map
	map_selector = MapSelector(data_columns, geojson_data, df)
	m.get_root().add_child(map_selector)

	# save to HTML file
	m.save('map/2018'+finename+'.html')
	print(f'Save 2018-{finename}.html')


def creat_municipio_map(finename):

	with open('merged_geo_test.geojson', 'r', encoding='utf-8') as f:
	    geojson_data = json.load(f)

	valid_state_codes = set(feature['properties']['CVEGEO'] for feature in geojson_data['features'])

	excel_file ='data/'+finename+'.xlsx'
	df=rename_columns(excel_file)
	df = df[df['Municipio'].str.len() >= 1]

	df.columns = df.columns.str.replace(r'^A\d{3}A\s*', '', regex=True)
	df = df.rename(columns={'Total de ingresos (millones de pesos)': 'Total Sales Value (millions of pesos)', 
		'Produccion bruta total (millones de pesos)': 'Total gross production (millions of pesos)', 
		'Valor agregado censal bruto (millones de pesos)': 'Gross census added value (millions of pesos)'})  


	df['CVE_ENT'] = df['Entidad'].apply(lambda x: x.split()[0].zfill(2))
	df['CVE_MUN'] = df['Municipio'].apply(lambda x: x.split()[0].zfill(3)) 
	df['CVEGEO'] = df[['CVE_ENT', 'CVE_MUN']].astype(str).apply(lambda x: ''.join(x), axis=1)  

	df = df[df['CVEGEO'].isin(valid_state_codes)]
	df = df[df['Año Censal'] == 2018]

	# Define selectable data columns
	data_columns = [
	    'Total Sales Value (millions of pesos)',
	    'Total gross production (millions of pesos)',
	    'Gross census added value (millions of pesos)',
	]

	m = folium.Map(location=[23.634501, -102.552784], zoom_start=5)

	template = """
	{% macro html(this, kwargs) %}
	<!DOCTYPE html>
	<html>
	<head>
	    <meta charset="utf-8">
	    <meta name="viewport" content="width=device-width, initial-scale=1.0">
	    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.js"></script>
	    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.css" />
	    <script src="https://cdnjs.cloudflare.com/ajax/libs/chroma-js/2.1.0/chroma.min.js"></script>
	    <style>
	        #map { height: 100vh; width: 100%; }
	        .info {
	            padding: 6px 8px;
	            font: 14px/16px Arial, Helvetica, sans-serif;
	            background: white;
	            background: rgba(255,255,255,0.8);
	            box-shadow: 0 0 15px rgba(0,0,0,0.2);
	            border-radius: 5px;
	        }
	        .info h4 { margin: 0 0 5px; color: #777; }
	        .legend {
	            line-height: 18px;
	            color: #555;
	        }
	        .legend i {
	            width: 18px;
	            height: 18px;
	            float: left;
	            margin-right: 8px;
	            opacity: 0.7;
	        }
	        .custom-tooltip {
	            background-color: white;
	            border: 1px solid #ccc;
	            padding: 5px;
	            font-size: 12px;
	        }
	    </style>
	</head>
	<body>
	    <div style="position: fixed; top: 10px; right: 10px; z-index:9999; font-size:14px;">
	        <select id="data-selector" style="width: 300px;">
	            {% for option in this.data_columns %}
	            <option value="{{ option }}">{{ option }}</option>
	            {% endfor %}
	        </select>
	    </div>
	    <div id="map"></div>
	    <script>
	        var dataColumns = {{ this.data_columns|tojson }};
	        var geojsonData = {{ this.geojson_data|tojson }};
	        var csvData = {{ this.csv_data|tojson }};
	        var map;
	        var currentLayer;
	        var legend;
	        
	        function createMap(selectedColumn) {
	            console.log("Creating map with selected column:", selectedColumn);
	            
	            if (!map) {
	                map = L.map('map').setView([23.634501, -102.552784], 5);
	                L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
	                    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
	                }).addTo(map);
	            } else {
	                if (currentLayer) {
	                    map.removeLayer(currentLayer);
	                }
	                if (legend) {
	                    map.removeControl(legend);
	                }
	            }
	            
	            var data = csvData.filter(function(row) {
	                return row[selectedColumn] !== null && row[selectedColumn] !== undefined && !isNaN(row[selectedColumn]);
	            });
	            
	            console.log("Filtered data:", data);
	            
	            var values = data.map(function(row) { return row[selectedColumn]; });
	            var minValue = Math.min.apply(null, values);
	            var maxValue = Math.max.apply(null, values);
	            
	            var colors = ['#EDF8FB', '#BFD3E6', '#9EBCDA', '#8C96C6', '#8856A7', '#810F7C','#7f007f','#6B006C','#5B005C'];
	            
	            var breaks = chroma.limits(values, 'q', 9);
	            
 	            
	            function getColor(value) {
	                if (value === null || isNaN(value)) return '#808080';
	                for (var i = 0; i < breaks.length; i++) {
	                    if (value <= breaks[i]) return colors[i];
	                }
	                return colors[colors.length - 1];
	            }
	            
	            function style(feature) {
	                var cvegeo = feature.properties.CVEGEO;
	                var municipalityData = data.find(function(row) {
	                    return row.CVEGEO === cvegeo;
	                });
	                var value = municipalityData ? municipalityData[selectedColumn] : null;
	                
	                return {
	                    fillColor: getColor(value),
	                    weight: 2,
	                    opacity: 1,
	                    color: 'white',
	                    fillOpacity: 0.7
	                };
	            }
	            
	            currentLayer = L.geoJSON(geojsonData, {
	                style: style,
	                onEachFeature: function(feature, layer) {
	                    var cvegeo = feature.properties.CVEGEO;
	                    var municipalityData = data.find(function(row) {
	                        return row.CVEGEO === cvegeo;
	                    });
	                    var value = municipalityData ? municipalityData[selectedColumn] : 'No data';
	                    var municipalityName = municipalityData ? municipalityData.Municipio.split(' ').slice(1).join(' ') : feature.properties.NOM_MUN;
	                    var stateName = municipalityData ? municipalityData.Entidad.split(' ').slice(1).join(' ') : feature.properties.NOM_ENT;
	                    layer.bindTooltip('State: ' + stateName + '<br>Municipality: ' + municipalityName + '<br>' + selectedColumn + ': ' + value, {
	                        permanent: false,
	                        direction: 'center',
	                        className: 'custom-tooltip'
	                    });
	                }
	            }).addTo(map);

	            legend = L.control({position: 'bottomright'});
	            legend.onAdd = function (map) {
	                var div = L.DomUtil.create('div', 'info legend');
	                var labels = [];
	                
	                div.innerHTML += '<h4>' + selectedColumn + '</h4>';
	                
	                for (var i = 0; i < breaks.length - 1; i++) {
	                    var from = breaks[i];
	                    var to = breaks[i + 1];
	                    
	                    labels.push(
	                        '<i style="background:' + colors[i] + '"></i> ' +
	                        from.toFixed(2) + (to ? '&ndash;' + to.toFixed(2) : '+'));
	                }
	                
	                div.innerHTML += labels.join('<br>');
	                return div;
	            };
	            legend.addTo(map);
	        }
	        
	        document.addEventListener('DOMContentLoaded', function() {
	            var dataSelector = document.getElementById('data-selector');
	            createMap(dataSelector.value);
	            
	            dataSelector.addEventListener('change', function() {
	                console.log("Dropdown value changed to:", this.value);
	                createMap(this.value);
	            });
	        });
	    </script>
	</body>
	</html>
	{% endmacro %}
	"""

	class MapSelector(MacroElement):
	    def __init__(self, data_columns, geojson_data, csv_data):
	        super(MapSelector, self).__init__()
	        self._template = JinjaTemplate(template)
	        self.data_columns = data_columns
	        self.geojson_data = geojson_data
	        self.csv_data = csv_data.to_dict('records')


	map_selector = MapSelector(data_columns, geojson_data, df)
	m.get_root().add_child(map_selector)

	m.save('map/2018'+finename+'.html')
	print(f'Save{2018}-{finename}.html')

# 加载新的数据集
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


def load_water_data(directory):
    dataframes = []
    sorted_files = sorted(
        os.listdir(directory), key=lambda x: int(x.split("_")[-1].split(".")[0])
    )
    for filename in sorted_files:
        if filename.endswith(".csv"):
            df = load_data(directory, filename)
            year = filename.split("_")[-1].split(".")[0]
            df["Year"] = year
            dataframes.append(df)
    return pd.concat(dataframes, ignore_index=True)


def load_estate_data(file):
    df = load_data("", file)
    df["Vacant"] = df["Vacant"].str.replace(",", "").astype(float)
    df["Original Vacant"] = df["Vacant"].copy()
    min_val, max_val = df["Vacant"].min(), df["Vacant"].max()
    df["Vacant"] = 10 * (df["Vacant"] - min_val) / (max_val - min_val)
    return df


def load_edu_data(directory):
    dataframes = []
    sorted_files = sorted(
        os.listdir(directory), key=lambda x: int(x.split("_")[-1].split("-")[1][:4])
    )
    for filename in sorted_files:
        if filename.endswith(".xlsx"):
            df = load_data(directory, filename)
            year = filename.split("_")[-1].split("-")[1][:4]
            df.columns = ["State"] + list(df.columns[1:])
            df["Year"] = year
            df = df.iloc[:-1, :]
            df = df[["State", df.columns[-2], "Year"]]
            df.rename(columns={df.columns[1]: "Egresados Total"}, inplace=True)
            if "Stem" in filename:
                df["Category"] = "STEM Graduates"
            else:
                df["Category"] = "Engineering Graduates"
            dataframes.append(df)
    return pd.concat(dataframes, ignore_index=True)


def load_sci_data(industry_dirs):
    dataframes = []
    for industry, directory in industry_dirs.items():
        df = load_data_from_directory(directory)
        df["Industry"] = industry
        dataframes.append(df)
    return pd.concat(dataframes, ignore_index=True)


def load_data_from_directory(directory):
    dataframes = []
    sorted_files = sorted(
        os.listdir(directory), key=lambda x: int(x.split("-")[-6][:4])
    )
    for filename in sorted_files:
        if filename.endswith(".csv"):
            df = load_data(directory, filename)
            year = filename.split("-")[-6][:4]
            df["Year"] = year
            dataframes.append(df)
    return pd.concat(dataframes, ignore_index=True)


edu_dir = "data/Edu"
water_dir = "data/Water"
estate_file = "data/Estate/Estate.csv"
industry_dirs = {
    "Auto Parts and Accessories": "data/Auto Parts and Accessories",
    "Motor Passenger Vehicles": "data/Motor Passenger Vehicles",
    "Electrical, Electronic Equipment": "data/Electrical, Electronic Equipment",
    "Medical Sciences Appliances": "data/Medical Sciences Appliances",
}

df_edu = load_edu_data(edu_dir)
df_water = load_water_data(water_dir)
df_estate = load_estate_data(estate_file)
df_sci = load_sci_data(industry_dirs)

df_edu["Year"] = pd.Categorical(
    df_edu["Year"], categories=[str(year) for year in range(2017, 2024)], ordered=True
)
df_sci["Year"] = pd.Categorical(
    df_sci["Year"], categories=[str(year) for year in range(2018, 2024)], ordered=True
)
df_water["Year"] = pd.Categorical(
    df_water["Year"], categories=sorted(df_water["Year"].unique()), ordered=True
)
df_water["usoindustrial"] = (
    df_water["usoindustrial"]
    .fillna(df_water["usocomercial"])
    .fillna(df_water["usodomestica"])
)
df_water = df_water[["ciudad", "Year", "usoindustrial"]]
df_bar_chart_edu = df_edu.groupby(["State", "Category", "Year"], as_index=False)[
    "Egresados Total"
].sum()

# Export the processed data (you can also leave it in the global namespace)
__all__ = [
    "df_edu", "df_water", "df_estate", "df_sci", "df_bar_chart_edu",
    "load_data", "rename_columns", "creat_state_map", "creat_municipio_map"
]


