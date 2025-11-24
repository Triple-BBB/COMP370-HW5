# borough_complaints.py

import argparse
import pandas as pd
from datetime import datetime
import csv
import sys # For stdout

def main():
    """
    Parses command-line arguments, loads 311 NYC data in chunks,
    filters it by date, groups complaints by type and borough,
    and outputs the counts.
    """
    parser = argparse.ArgumentParser(
        description="Analyzes NYC 311 complaint data to count complaint types per borough within a specified creation date range."
    )
    parser.add_argument(
        '-i', '--input', type=str, required=True,
        help='Path to the input CSV file containing NYC 311 data.'
    )
    parser.add_argument(
        '-s', '--start_date', type=str, required=True,
        help='Start date for filtering incidents (YYYY-MM-DD format).'
    )
    parser.add_argument(
        '-e', '--end_date', type=str, required=True,
        help='End date for filtering incidents (YYYY-MM-DD format). The end date is inclusive.'
    )
    parser.add_argument(
        '-o', '--output', type=str,
        help='Optional: Path to an output CSV file. If not specified, results are printed to stdout.'
    )

    args = parser.parse_args()

    # --- Date Parsing and Validation ---
    try:
        start_dt = datetime.strptime(args.start_date, '%Y-%m-%d')
        # To make the end date inclusive for the entire day, set time to 23:59:59
        end_dt = datetime.strptime(args.end_date, '%Y-%m-%d').replace(hour=23, minute=59, second=59)
    except ValueError:
        print("Error: Invalid date format. Please use YYYY-MM-DD.", file=sys.stderr)
        parser.print_help(sys.stderr)
        return

    if start_dt > end_dt:
        print("Error: Start date cannot be after end date.", file=sys.stderr)
        parser.print_help(sys.stderr)
        return

    # --- Data Processing Logic (Memory-Efficient with chunks) ---
    all_results = pd.DataFrame(columns=['Complaint Type', 'Borough', 'count'])
    chunk_size = 50000 # Adjust this based on available RAM, 50k is a good starting point for 1GB RAM

    print(f"Processing data in chunks of {chunk_size} rows...", file=sys.stderr)

    try:
        # Use iterator=True to get a TextFileReader object
        # Specify dtypes to help pandas parse efficiently
        # Use 'str' for potential string columns to avoid mixed type inference warnings
        df_iter = pd.read_csv(
            args.input,
            dtype={'Unique Key': str, 'Complaint Type': str, 'Borough': str, 'Created Date': str},
            iterator=True,
            chunksize=chunk_size,
            low_memory=False # Keep False if you explicitly define dtypes for all columns
        )

        for i, chunk_df in enumerate(df_iter):
            # Convert 'Created Date' to datetime objects within the chunk
            chunk_df['Created Date'] = pd.to_datetime(chunk_df['Created Date'], errors='coerce')

            # Drop rows with missing essential data *within the chunk*
            chunk_df.dropna(subset=['Created Date', 'Borough', 'Complaint Type'], inplace=True)

            # Filter by date range within the chunk
            filtered_chunk = chunk_df[
                (chunk_df['Created Date'] >= start_dt) &
                (chunk_df['Created Date'] <= end_dt)
            ]

            # Group and count for the current chunk
            chunk_results = filtered_chunk.groupby(['Complaint Type', 'Borough']).size().reset_index(name='count')

            # Aggregate results
            all_results = pd.concat([all_results, chunk_results], ignore_index=True)
            print(f"Processed chunk {i+1}...", file=sys.stderr)

        # Final aggregation across all chunks
        # Group by Complaint Type and Borough and sum the counts
        final_results = all_results.groupby(['Complaint Type', 'Borough'])['count'].sum().reset_index()

    except FileNotFoundError:
        print(f"Error: Input file '{args.input}' not found.", file=sys.stderr)
        return
    except KeyError as e:
        print(f"Error: Required column not found in the CSV: {e}. Please ensure your CSV has 'Created Date', 'Complaint Type', 'Borough' columns.", file=sys.stderr)
        return
    except Exception as e:
        print(f"An unexpected error occurred during data processing: {e}", file=sys.stderr)
        return

    # Ensure the output columns are in the specified order and renamed
    final_results.rename(columns={'Complaint Type': 'complaint type'}, inplace=True)
    final_results = final_results[['complaint type', 'Borough', 'count']]

    # --- Output Results ---
    if args.output:
        try:
            final_results.to_csv(args.output, index=False)
            print(f"Results successfully saved to {args.output}", file=sys.stderr)
        except Exception as e:
            print(f"Error saving results to '{args.output}': {e}", file=sys.stderr)
    else:
        # Print header, then data without header
        print("complaint type,borough,count")
        print(final_results.to_csv(index=False, header=False, lineterminator=''))

if __name__ == '__main__':
    main()
