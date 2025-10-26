# AccessBridge Site Selection Dashboard v0.9

## README

---

## Table of Contents

1. **Technical Details**
   - Overview
   - Architecture
   - Dependencies
   - Data Sources and Management
   - Layout Structure
   - Callback Functions
   - Deployment

2. **User Manual**
   - Introduction
   - Dashboard Overview
   - Using the Dashboard
     - Folium Map
     - Site Selection Metrics
     - Workforce and Salary Analysis
     - Workforce Map Analysis
     - Sectoral Data Analysis
     - Supply Chain Integration
     - Production Indicators Census
     - Real Estate and Water Prices
     - Labor and Talent Analysis
     - Radar Chart Overview
     - Distance Calculation
   - Troubleshooting

---

## 1. Technical Details

### Overview

The AccessBridge Site Selection Dashboard v0.1 is a web-based tool designed to assist decision-makers in selecting optimal sites for various industrial and economic purposes across Mexico. The dashboard leverages multiple datasets to provide a comprehensive view of different metrics, including economic complexity, workforce data, real estate prices, and more. The dashboard is built using Python's Dash framework, incorporating Plotly for interactive visualizations and Folium for geospatial mapping.

### Architecture

The dashboard is structured around Dash components, with Bootstrap providing the UI framework. It integrates several Python libraries to manage data processing, visualization, and interactivity. The architecture is modular, allowing for easy updates and scalability.

- **Dash**: Core framework for building the dashboard.
- **Plotly**: Used for generating interactive charts and graphs.
- **Folium**: Provides geospatial mapping capabilities.
- **Pandas**: Handles data manipulation and analysis.
- **GeoPandas**: Extends Pandas to include geospatial data support.
- **Dash Bootstrap Components**: Enables Bootstrap styling and layout management.

### Dependencies

Ensure that the following Python libraries are installed before running the application:


```bash
pip install -r requirements.txt
```

If you prefer to install the dependencies manually, you can use the following command:

```bash
pip install dash dash-bootstrap-components geopandas pandas folium plotly requests branca
```

### Callback Functions

Callback functions are used to make the dashboard interactive. They update the visualizations and data displayed based on user input. The callbacks are organized into logical groups corresponding to the different sections of the dashboard. 

Here are some examples of how callbacks are used:

- **Dropdown Selections:** When the user selects different options from dropdown menus (e.g., selecting a state or data category), the callback functions update the corresponding charts and graphs to reflect the new data.
- **Map Interactions:** The map updates based on user interactions, such as selecting different map layers or data to display.
- **Graph Updates:** Graphs such as bar charts, line charts, and radar charts are dynamically updated based on user inputs from radio buttons, sliders, and dropdowns.

### Deployment

To deploy the AccessBridge Site Selection Dashboard, follow these steps:

1. **Local Deployment:**
   - Ensure that all required dependencies are installed.
   - Place all the relevant data files in the correct directories as specified in the code.
   - Run the `app_v0.9.py` script to launch the dashboard locally.
   - Access the dashboard by navigating to `http://127.0.0.1:8050/` in your web browser.

2. **Cloud Deployment:**
   - For cloud deployment (e.g., on Heroku), ensure that your environment is properly set up with the necessary Python packages.
   - Deploy the app using your preferred method (e.g., pushing the repository to Heroku using Git).
   - Configure environment variables and file paths to match the deployment environment.
   - Ensure that the app is properly scaled and that any necessary resources (like data storage) are accessible.

---

## 2. User Manual

### Introduction

The AccessBridge Site Selection Dashboard provides an interactive interface for exploring various metrics relevant to site selection in Mexico. This tool is designed to aid in making informed decisions by providing detailed visualizations and data analysis.

### Dashboard Overview

The dashboard is divided into several key sections, each providing different insights:

- **Folium Map:** Displays geospatial data related to economic complexity and other metrics.
- **Site Selection Metrics:** Summarizes key site selection metrics such as bureaucracy and economic complexity.
- **Workforce and Salary Analysis:** Analyzes workforce numbers and average monthly wages across different states.
- **Workforce Map Analysis:** Visualizes workforce data by municipality.
- **Sectoral Data Analysis:** Provides insights into the number of companies and employees in specific sectors.
- **Supply Chain Integration:** Focuses on international export sales by industry.
- **Production Indicators Census:** Displays production-related metrics by industry.
- **Real Estate and Water Prices:** Shows industrial real estate and water prices.
- **Labor and Talent Analysis:** Focuses on labor market metrics, particularly STEM and engineering graduates.
- **Radar Chart Overview:** Provides a comparative radar chart for workforce and other metrics.
- **Distance Calculation:** Calculates the driving distance and time between two selected points.

### Using the Dashboard

#### Folium Map

- **Map Display:** The map visualizes economic complexity and other metrics across different regions in Mexico.
- **Interaction:** Users can select different data categories and states to update the map view.

#### Site Selection Metrics

- **Overview:** This section provides a summary of key metrics such as bureaucracy and macroeconomic factors.
- **Filters:** Users can filter data by group and sub-category to refine the metrics displayed.

#### Workforce and Salary Analysis

- **Data Analysis:** This section analyzes workforce numbers and average monthly wages.
- **Filters:** Users can filter by occupation and data type (Workforce or Monthly Wage).

#### Workforce Map Analysis

- **Map Display:** The map visualizes workforce data by municipality.
- **Filters:** Users can select occupation and data type, as well as adjust the year using a slider.

#### Sectoral Data Analysis

- **Overview:** This section visualizes the number of companies and employees in specific sectors.
- **Data Types:** Users can switch between viewing the number of companies and the number of employees.

#### Supply Chain Integration

- **Focus:** This section provides insights into international export sales across different industries.
- **Filters:** Users can select the year, category (e.g., Trade Value or Share), and industry.

#### Production Indicators Census

- **Overview:** Displays production-related metrics by industry.
- **Filters:** Users can select the dataset (e.g., Auto Parts) and metric (e.g., Total Sales Value).

#### Real Estate and Water Prices

- **Data Visualization:** This section provides insights into industrial real estate and water prices.
- **Charts:** Users can view bar charts for real estate prices and line charts for water prices.

#### Labor and Talent Analysis

- **Focus:** This section analyzes labor market metrics, particularly STEM and engineering graduates.
- **Filters:** Users can select the year and category (e.g., Engineering Graduates).

#### Radar Chart Overview

- **Chart Display:** The radar chart provides a comparative view of workforce data, economic complexity, and other metrics.
- **Interactivity:** The chart updates based on user selections.

#### Distance Calculation

- **Functionality:** Calculates the driving distance and time between two points.
- **Origin and Destination Selection:** Choose the origin and destination for distance calculation.

### Troubleshooting

If you encounter issues while using the dashboard, consider the following steps:

1. **Check Dependencies:** Ensure all required Python packages are installed.
2. **Data Integrity:** Verify that all datasets are correctly formatted and placed in the appropriate directories.
3. **Browser Compatibility:** Ensure you are using a compatible web browser (e.g., Chrome, Firefox).
4. **Error Messages:** Refer to error messages in the terminal for specific issues related to the code or data.
