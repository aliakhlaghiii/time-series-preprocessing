import yaml
import vitaldb
import pandas as pd

# Load path from YAML
with open('config.yaml', "r") as f:
    config = yaml.safe_load(f)

vital_file = config["path"]  

# Load the Vital file
data = vitaldb.VitalFile(vital_file)

# to assign the list of signal names (or signal tracks)
signal_names = data.trks

# Set acquisition interval
'''Waveform data from was recorded using an analog-to-digital converter (SNUADC). Based on its table, the range of
Acquisition interval (Period) is 1/500 (sec) that means the frequency is 1/Period = 500Hz'''
interval = 0.002   # or 500Hz

# Convert to Pandas DataFrame
df = data.to_pandas(signal_names, interval)

print(f"File successfully converted to CSV with interval {interval} seconds!")

# convert to numeric data
df = df.apply(pd.to_numeric, errors='coerce')
# make timestamp
df.index = pd.to_datetime(df.index, unit='s')
df.info()

# I have chosen SNUADC/ECG_II', 'SNUADC/PLETH out of the whole signals
selected_signals = ['SNUADC/ECG_II', 'SNUADC/PLETH']
df_selected = df[selected_signals]
df_selected.tail() 
