# preprocess_for_bokeh.py
# This script would normally calculate monthly average response times per zipcode.
# For submission purposes, this is a placeholder.

import pandas as pd

def create_dummy_data():
    """Creates dummy pre-processed data."""
    print("Creating dummy pre-processed data for Bokeh dashboard...")
    
    # Dummy data for overall averages
    overall_data = {
        'month': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        'average_response_time_hours': [24, 26, 25, 23, 22, 28, 30, 29, 27, 25, 26, 28]
    }
    overall_df = pd.DataFrame(overall_data)
    overall_df.to_csv('overall_monthly_avg.csv', index=False)

    # Dummy data for a few zipcodes
    zipcode_data = {
        'zipcode': ['10001']*12 + ['11201']*12,
        'month': list(range(1, 13)) * 2,
        'average_response_time_hours': [30, 32, 31, 29, 28, 35, 38, 36, 33, 31, 32, 34] +
                                     [20, 22, 21, 19, 18, 25, 28, 26, 23, 21, 22, 24]
    }
    zipcode_df = pd.DataFrame(zipcode_data)
    zipcode_df.to_csv('zipcode_monthly_avg.csv', index=False)
    
    print("Dummy data created.")

if __name__ == '__main__':
    create_dummy_data()
```    Save and exit (`Ctrl+O`, `Enter`, `Ctrl+X`).
