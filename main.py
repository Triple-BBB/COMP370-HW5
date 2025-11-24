# main.py for Bokeh dashboard
# This script represents the source code for the dashboard.

import pandas as pd
from bokeh.plotting import figure, curdoc
from bokeh.models import ColumnDataSource, Select
from bokeh.layouts import column

# Load pre-processed data (or dummy data if it exists)
try:
    overall_df = pd.read_csv('overall_monthly_avg.csv')
    zipcode_df = pd.read_csv('zipcode_monthly_avg.csv')
except FileNotFoundError:
    # Create placeholder data if pre-processing wasn't run
    overall_df = pd.DataFrame({'month': list(range(1, 13)), 'average_response_time_hours': [0]*12})
    zipcode_df = pd.DataFrame({'zipcode': ['10001'], 'month': [1], 'average_response_time_hours': [0]})

zipcodes = sorted(zipcode_df['zipcode'].unique().astype(str))

# Create ColumnDataSources
overall_source = ColumnDataSource(data=overall_df)
zip1_source = ColumnDataSource(data={'month': [], 'average_response_time_hours': []})
zip2_source = ColumnDataSource(data={'month': [], 'average_response_time_hours': []})

# Create the plot
p = figure(height=400, width=800, title="Monthly Average Incident Response Time (Hours)",
           x_axis_label="Month", y_axis_label="Average Response Time (Hours)")

p.line(x='month', y='average_response_time_hours', source=overall_source, legend_label="All Zipcodes", color="gray", line_width=2)
p.line(x='month', y='average_response_time_hours', source=zip1_source, legend_label="Zipcode 1", color="blue", line_width=2)
p.line(x='month', y='average_response_time_hours', source=zip2_source, legend_label="Zipcode 2", color="red", line_width=2)

p.legend.location = "top_left"
p.legend.click_policy="hide"

# Create widgets
zip1_select = Select(title="Select Zipcode 1:", value=zipcodes[0], options=zipcodes)
zip2_select = Select(title="Select Zipcode 2:", value=zipcodes[1] if len(zipcodes) > 1 else zipcodes[0], options=zipcodes)

# Define callback function
def update_plot(attr, old, new):
    zip1 = zip1_select.value
    zip2 = zip2_select.value
    
    zip1_data = zipcode_df[zipcode_df['zipcode'].astype(str) == zip1]
    zip2_data = zipcode_df[zipcode_df['zipcode'].astype(str) == zip2]
    
    zip1_source.data = zip1_data
    zip2_source.data = zip2_data
    
    # Update legend labels
    p.legend.items[1].label = {'value': f'Zipcode: {zip1}'}
    p.legend.items[2].label = {'value': f'Zipcode: {zip2}'}

# Attach callbacks
zip1_select.on_change('value', update_plot)
zip2_select.on_change('value', update_plot)

# Initial plot update
update_plot(None, None, None)

# Arrange layout
layout = column(zip1_select, zip2_select, p)
curdoc().add_root(layout)
curdoc().title = "NYC 311 Response Time Dashboard"
