import os
import glob
import pandas as pd
import matplotlib.pyplot as plt

# Function to extract data points from the specified text file
def extract_data_points(file_path):
    data_points = []
    column_names = []

    with open(file_path, 'r') as file:
        lines = file.readlines()
        
        # Flag to indicate when we are in the Data Points section
        in_data_points_section = False
        
        for line in lines:
            # Check for the start of the Data Points section
            if 'Data Points' in line:
                in_data_points_section = True
                continue
            
            # Check for the end of the Data Points section
            if in_data_points_section:
                if line.strip() == "":  # Stop if we hit an empty line
                    break
                
                # Split the line by whitespace
                columns = line.split()
                
                # Check if we need to set column names
                if not column_names:
                    column_names = columns  # Set column names from the first data line
                    continue
                
                # Add data points to the list
                if len(columns) >= 2:  # Ensure there are enough columns
                    nm = columns[0]
                    percent_T = columns[1]
                    data_points.append((float(nm), float(percent_T)))  # Convert to float

    # Create a DataFrame from the data points
    df = pd.DataFrame(data_points, columns=column_names)
    return df

# Function to create a result dictionary from the text files
def create_result_dict(test_date):
    result = {}  # Dictionary to store the content of txt files
  
    # Create result dictionary
    for folder in test_date:
        folder_path = os.path.join('./data', folder)
        
        # Use glob to find all .txt files in the folder
        txt_files = glob.glob(os.path.join(folder_path, '*.txt'))

        # Initialize a sub-dictionary for the current folder
        result[folder] = {}
        
        # Read each .txt file manually
        for txt_file in txt_files:
            txt_filename = os.path.basename(txt_file)  # Extract the filename
            data_points = extract_data_points(txt_file)
            result[folder][txt_filename.split('.')[0]] = data_points

    return result

# Function to plot data by run
def plot_data_by_run(result):
    # Second loop: Plot the data
    for folder in result:
        plt.figure(figsize=(12, 6))  # Set the figure size for the plot
        
        for txt_filename in result[folder]:
            data_points = result[folder][txt_filename]  # Get the data for the specific text file
            
            # Plotting the data
            plt.plot(data_points['nm'], data_points['%T'], label=txt_filename)

        # Customizing the plot
        plt.title(f'Soaking Test - {folder}')
        plt.xlabel('Wavelength (nm)')
        plt.ylabel('Transmittance (%)')
        plt.legend()
        plt.grid()
        plt.savefig(f'./img/{folder}.png')  # Save the plot as a PNG file
        plt.clf()  # Clear the current figure for the next plot

# Function to plot data by type
def plot_data_by_type(result):
    # Create another set of plots for each text file
    for txt_filename in result[list(result.keys())[0]].keys():  # Loop through the first folder's files
        plt.figure(figsize=(12, 6))  # Set the figure size for the new plot
        
        for folder in result:
            data_points = result[folder][txt_filename]  # Get the data for the specific text file

            # Plotting the data for each folder
            plt.plot(data_points['nm'], data_points['%T'], label=folder)

        # Customizing the plot
        plt.title(f'Soaking Test - {txt_filename}')
        plt.xlabel('Wavelength (nm)')
        plt.ylabel('Transmittance (%)')
        plt.legend()
        plt.grid()
        plt.savefig(f'./img/{txt_filename}_comparison.png')  # Save the comparison plot
        plt.clf()  # Clear the current figure for the next plot

# Function to plot relative transmittance of T_sampled / T_water
def plot_relative_transmittance(result):
    plt.figure(figsize=(12, 6))  # Set the figure size for the plot

    for folder in result:
        # Extract water and blacksheet transmittance
        water_data = result[folder].get('Water')
        blacksheet_data = result[folder].get('Blacksheet')

        if water_data is not None and blacksheet_data is not None:
            # Calculate relative transmittance
            relative_transmittance = blacksheet_data['%T'] / water_data['%T']
            
            # Plotting the relative transmittance for each folder
            plt.plot(blacksheet_data['nm'], relative_transmittance, label=folder)

    # Customizing the plot
    plt.title('Soaking Test - Relative Transmittance (T_sampled / T_water)')
    plt.xlabel('Wavelength (nm)')
    plt.ylabel('Relative Transmittance (T_sampled / T_water)')
    plt.legend()
    plt.grid()
    plt.savefig('./img/relative_transmittance.png')  # Save the comparison plot
    plt.clf()  # Clear the current figure for the next plot

def main():
    # List all folders in the './data' directory
    test_date = os.listdir('./data')

    result = create_result_dict(test_date)

    plot_data_by_run(result)

    plot_data_by_type(result)

    plot_relative_transmittance(result)

    # import pdb; pdb.set_trace()

if __name__ == '__main__':
    main()