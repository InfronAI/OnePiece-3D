"""A narrow parallel grit channel for voiced consonants and pressed vowels."""
from desk import *
def grit(x,depth):
    z=x.astype('f')
    # Follow voiced glottal energy at 100 Hz. Bypass quiet breath and sibilants.
    thin=filter_(z,72,1130,3)
    lens=N(.045); hop=N(.01)
    block=np.lib.stride_tricks.sliding_window_view(np.pad(thin,(lens//2,lens//2)),lens)[::hop]
    # Short-window autocorrelation, normalized by overlap energy.
    shape=np.hanning(lens)
    K=4096
    corr=np.fft.irfft(np.abs(np.fft.rfft(block*shape,K,axis=-1))**2,n=K,axis=-1)
    taper=np.maximum(.047,np.correlate(shape,shape,'full')[lens-1:]/(shape@shape))
    corr=corr[:,:N(.016)]/np.maximum(corr[:,0,None],.000001)
    corr/=taper[:corr.shape[1]]
    lo=round(SR/350);hi=round(SR/77)
    g=corr[:,lo:hi]
    local=(g>corr[:,lo-1:hi-1]) & (g>=corr[:,lo+1:hi+1])
    peak=np.argmax((g*local)*(1.-.197*np.linspace(0.,1.,hi-lo)),axis=1)
    quality=(g*local)[np.arange(len(peak)),peak]
    f0=SR/(lo+peak)
    valid=np.flatnonzero(quality>.38)
    if len(valid)<2:return z
    t=np.arange(len(z))/hop
    # Slight alternating pressure on successive glottal cycles plus filtered turbulence.
    pitch=np.interp(t,valid,f0[valid])
    env=smooth(np.interp(t,np.arange(len(quality)),(quality-.31)/.49))
    bed=window_level(thin)
    env*=smooth(bed/(max(1.e-6,bed.max())*.34))
    rng=rand(17903)
    split=osc(pitch*(.493+.018*warble(rng,t/SR*hop,.07)))
    sub=thin*split
    ring=norm(filter_(sub,82,1170),db(rms(thin)))
    body=filter_(z,117,3120)
    growl=filter_(np.tanh(body*8.3)*.17-body*.67,129,3850)
    texture=filter_(z,53,3690)*noise(rng,t,29,111)
    veneer=filter_(growl,670,3130)
    y=z+(depth*env*(.356*ring+.473*growl+.131*texture+.29*veneer)).astype('f')
    y=band_eq(y,145,1.05,depth*1.91)
    return y*(rms(z)/rms(y))
