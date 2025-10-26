import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px
import os

# Define the directory paths for each industry
industry_dirs = {
    "Auto Parts and Accessories": "data/Auto Parts and Accessories",
    "Motor Passenger Vehicles": "data/Motor Passenger Vehicles",
    "Electrical, Electronic Equipment": "data/Electrical, Electronic Equipment",
    "Medical Sciences Appliances": "data/Medical Sciences Appliances",
}


def load_data_from_directory(directory):
    dataframes = []
    # Sort the files based on the year extracted from the filename
    sorted_files = sorted(os.listdir(directory), key=lambda x: int(x.split("-")[-6][:4]))
    for filename in sorted_files:
        if filename.endswith(".csv"):
            df = pd.read_csv(os.path.join(directory, filename))
            year = filename.split("-")[-6][:4]
            df["Year"] = year
            dataframes.append(df)
    return pd.concat(dataframes, ignore_index=True)


# Load data for all industries
dataframes = []
for industry, directory in industry_dirs.items():
    df = load_data_from_directory(directory)
    df["Industry"] = industry
    dataframes.append(df)

# Combine the dataframes for all industries
df_combined = pd.concat(dataframes, ignore_index=True)

# Ensure the 'Year' column is of string type and categorical with the correct order
df_combined["Year"] = pd.Categorical(
    df_combined["Year"],
    categories=[str(year) for year in range(2018, 2024)],
    ordered=True,
)

# Filter data for the last 10 years only
df_combined = df_combined[
    df_combined["Year"].isin([str(year) for year in range(2013, 2024)])
]

# Get default selections
default_year = df_combined["Year"].min()
default_category = "Trade Value"
default_industry = df_combined["Industry"].unique()[0]

# Dash application
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])

app.layout = dbc.Container(
    [
        html.H1("Supply Chain Integration", className="text-center mb-4"),
        html.H2("International Export Sales", className="text-center mb-4"),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.Label("Select a Year", className="text-white"),
                        dcc.Dropdown(
                            id="year-dropdown",
                            options=[
                                {"label": year, "value": year}
                                for year in df_combined["Year"].cat.categories
                            ],
                            value=default_year,
                            className="mb-4",
                            style={"backgroundColor": "#333", "color": "#fff"},
                        ),
                        html.Div(id="selected-year", className="text-white mt-2"),
                    ],
                    width=4,
                ),
                dbc.Col(
                    [
                        html.Label("Select a Category", className="text-white"),
                        dcc.Dropdown(
                            id="category-dropdown",
                            options=[
                                {"label": "Trade Value", "value": "Trade Value"},
                                {"label": "Share", "value": "Share"},
                            ],
                            value=default_category,
                            className="mb-4",
                            style={"backgroundColor": "#333", "color": "#fff"},
                        ),
                        html.Div(id="selected-category", className="text-white mt-2"),
                    ],
                    width=4,
                ),
                dbc.Col(
                    [
                        html.Label("Select an Industry", className="text-white"),
                        dcc.Dropdown(
                            id="industry-dropdown",
                            options=[
                                {"label": industry, "value": industry}
                                for industry in df_combined["Industry"].unique()
                            ],
                            value=default_industry,
                            className="mb-4",
                            style={"backgroundColor": "#333", "color": "#fff"},
                        ),
                        html.Div(id="selected-industry", className="text-white mt-2"),
                    ],
                    width=4,
                ),
            ],
            className="mt-3 mb-3",
        ),
        dbc.Row(
            [
                dbc.Col([dcc.Graph(id="line-chart")], width=12),
            ]
        ),
        dbc.Tabs(
            [
                dbc.Tab(
                    label="Bar Chart",
                    tab_id="bar-tab",
                    children=[
                        dbc.Row(
                            [
                                dbc.Col([dcc.Graph(id="bar-chart")], width=12),
                            ]
                        )
                    ],
                ),
                dbc.Tab(
                    label="Pie Chart",
                    tab_id="pie-tab",
                    children=[
                        dbc.Row(
                            [
                                dbc.Col([dcc.Graph(id="pie-chart")], width=12),
                            ]
                        )
                    ],
                ),
            ],
            id="tabs",
            active_tab="bar-tab",
        ),
        html.Footer(
            [
                html.Div(
                    "© 2024 Your Company. All rights reserved.",
                    className="text-center mt-4",
                ),
            ],
            className="footer bg-dark text-white",
        ),
    ],
    fluid=True,
    className="bg-dark text-white",
)


@app.callback(
    [
        Output("bar-chart", "figure"),
        Output("pie-chart", "figure"),
        Output("line-chart", "figure"),
        Output("selected-year", "children"),
        Output("selected-category", "children"),
        Output("selected-industry", "children"),
    ],
    [
        Input("year-dropdown", "value"),
        Input("category-dropdown", "value"),
        Input("industry-dropdown", "value"),
    ],
)
def update_visuals(selected_year, category, industry):
    filtered_df = df_combined[
        (df_combined["Year"] == selected_year) & (df_combined["Industry"] == industry)
    ]

    bar_chart = px.bar(
        filtered_df,
        x="State",
        y=category,
        title=f"{category} in {selected_year} for {industry}",
        template="plotly_dark",
    )

    pie_chart = px.pie(
        filtered_df,
        names="State",
        values=category,
        title=f"{category} distribution in {selected_year} for {industry}",
        template="plotly_dark",
    )

    line_chart = px.line(
        df_combined[df_combined["Industry"] == industry],
        x="Year",
        y=category,
        color="State",
        title=f"{category} over Years for {industry}",
        category_orders={"Year": [str(year) for year in range(2013, 2024)]},
        template="plotly_dark",
    )

    selected_year_text = (
        f"Selected Year: {selected_year}" if selected_year else "No year selected"
    )
    selected_category_text = f"Selected Category: {category}"
    selected_industry_text = f"Selected Industry: {industry}"

    return (
        bar_chart,
        pie_chart,
        line_chart,
        selected_year_text,
        selected_category_text,
        selected_industry_text,
    )


if __name__ == "__main__":
    app.run_server(debug=True)
