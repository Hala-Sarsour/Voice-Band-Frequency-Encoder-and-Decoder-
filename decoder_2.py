import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
from config import FS,N_SAMPLES,ENCODING
from scipy.signal import butter, sosfiltfilt
def bandpass(wc1,wc2,fs,order=5):
    nyq=0.5*fs
    low=wc1/nyq
    high=wc2/nyq
    return butter(order,[low,high],btype='bandpass',output='sos')
def highpass(wc, fs, order=5):
    nyq = 0.5 * fs
    return butter(order, wc/nyq, btype='highpass', output='sos')

def rms(value):
    return np.sqrt(np.mean(value**2))

def decode(segment):
    BW=50
    order=8
    lows=[400,600,1000]
    mids=[800,1200,2000]
    highs=[1600,2400,4000]
    max_low=-1
    low_f=0
    for j in range(len(lows)):
        wc1=lows[j]-BW/2
        wc2=lows[j]+BW/2
        e=rms(sosfiltfilt(bandpass(wc1,wc2,FS,order),segment))
        if e>max_low:
            low_f=lows[j]
            max_low=e
    max_mid=-1
    mid_f=0
    for j in range(len(mids)):
        wc1=mids[j]-BW/2
        wc2=mids[j]+BW/2
        e=rms(sosfiltfilt(bandpass(wc1,wc2,FS,order),segment))
        if e>max_mid:
            mid_f=mids[j]
            max_mid=e
    max_high=-1
    high_f=0
    for j in range(len(highs)):
        wc1=highs[j]-BW/2
        wc2 = min(highs[j] + BW/2, FS/2 - 1)
        if highs[j] == 4000:
            sos = highpass(3800, FS, order)
        else:
            sos = bandpass(wc1,wc2,FS,order)
        e = rms(sosfiltfilt(sos, segment))
        if e>max_high:
            high_f=highs[j]
            max_high=e
    freqs=(low_f,mid_f,high_f)
    if freqs==(1000,2000,4000):
        return ' '
    ch=next((k for k, v in ENCODING.items() if v == freqs),None)
    if ch is None:
        return '?'
    lowercase_e=rms(sosfiltfilt(bandpass(50,150,FS,order),segment))
    uppercase_e=rms(sosfiltfilt(bandpass(150,250,FS,order),segment))
    if lowercase_e>uppercase_e:
        return ch.lower()
    else:
        return ch.upper()

if __name__=="__main__":
    fs=8000
    file=input("enter file name:")
    rate, data=wavfile.read(file)
    lows=[400,600,1000]
    mids=[800,1200,2000]
    highs=[1600,2400,4000]
    if data.ndim > 1:
        data = data[:, 0]
    data = data.astype(np.float64) / 32767.0
    no_of_seg=len(data)//N_SAMPLES
    result=[]
    for i in range(no_of_seg):
        seg = data[i*N_SAMPLES : (i+1)*N_SAMPLES]
        result.append(decode(seg))
    string=''.join(result)
    print(string)
        
