from pathlib import Path

import pandas as pd
import vitaldb
import yaml

CONFIG_FILE = Path(__file__).with_name('config.yaml')

# The waveforms were recorded with an analog-to-digital converter (SNUADC) at 500 Hz,
# so there is one sample every 1/500 = 0.002 seconds.
SAMPLING_RATE = 500

ECG = 'SNUADC/ECG_II'
PLETH = 'SNUADC/PLETH'
MONITOR_HR = 'Solar8000/HR'  # heart rate from the bedside monitor, used only as a reference


def load_path(config_file=CONFIG_FILE):
    '''Read the path of the .vital file from the YAML config.
    A relative path is relative to the config file.'''
    config_file = Path(config_file)
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    return (config_file.parent / Path(config['path']).expanduser()).resolve()


def load_signals(vital_file=None, signal_names=(ECG, PLETH, MONITOR_HR)):
    '''Load the selected signals from a .vital file into a DataFrame, indexed by time in seconds.'''
    vital_file = Path(vital_file) if vital_file else load_path()
    if not vital_file.exists():
        raise FileNotFoundError(f'{vital_file} not found. See "Get the data" in the README.')

    signal_names = list(signal_names)
    data = vitaldb.VitalFile(str(vital_file), signal_names)
    df = data.to_pandas(signal_names, 1 / SAMPLING_RATE)
    df = df.apply(pd.to_numeric, errors='coerce')
    df.index = pd.Index(df.index / SAMPLING_RATE, name='Time (s)')
    return df


if __name__ == '__main__':
    signals = load_signals()
    signals.info()
    print(signals[[ECG, PLETH]].tail())
