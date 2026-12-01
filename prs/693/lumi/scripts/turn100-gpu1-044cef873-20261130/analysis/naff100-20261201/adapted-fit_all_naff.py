def fit_all_naff(raw,functions,p0):
    ids,starts,counts=np.unique(raw['id'],return_index=True,return_counts=True)
    same=raw['id'][1:]==raw['id'][:-1]
    steps=(raw['station'][1:].astype(int)-raw['station'][:-1].astype(int))%8
    assert not np.any(same&((steps!=1)|(np.diff(raw['time'])<=0)))
    assert counts.min()>=WINDOW_COUNTS[0] and counts.max()<=WINDOW_COUNTS[1]
    result={'id':ids,'n_crossings':counts};events=[];serial_checks=[]
    for key in ['Qx','Qy','coherence_x','coherence_y','phase_Qx','phase_Qy','library_coherence_x','library_coherence_y']:
        result[key]=np.full(len(ids),np.nan)
    for n in np.unique(counts):
        selected=np.flatnonzero(counts==n)
        print('NAFF group N=%s: %s particles'%(n,len(selected)),flush=True)
        j=np.arange(n);t=j-(n-1)/2.;window=np.sin(np.pi*j/(n-1))**4;library_window=hann(j,order=2)
        # Submit bounded batches to prevent accumulation of all signal arrays.
        for begin in range(0,len(selected),6144):
            pending=[]
            for first in range(begin,min(begin+6144,len(selected)),512):
                loc=selected[first:first+512]
                block=raw[starts[loc,None]+j]
                x,y=signals(block,functions,p0)
                for axis,z in [('x',x),('y',y)]:
                    centered=z-z.mean(axis=1,keepdims=True)
                    pending.append((loc,axis,centered,POOL.submit(estimate_batch,centered)))
            for loc,axis,z,future in pending:
                f,notes=future.result();q=-8*f
                result['Q'+axis][loc]=q
                result['phase_Q'+axis][loc]=-8*np.sum(np.unwrap(np.angle(z),axis=1)*t,axis=1)/(2*np.pi*np.sum(t*t))
                for w,name in [(window,'coherence_'),(library_window,'library_coherence_')]:
                    weighted=z*w;denom=np.sum(abs(weighted),axis=1)
                    amp=abs(np.sum(weighted*np.exp(-2j*np.pi*f[:,None]*j),axis=1))
                    result[name+axis][loc]=np.divide(amp,denom,out=np.zeros_like(amp),where=denom>0)
                events.extend(dict(id=int(ids[loc[v['index']]]),axis=axis,**v)for v in notes)
                if len(serial_checks)<8:
                    direct=float(nafflib.tune(z[0],window_order=2,window_type='hann'))
                    consistent=bool(direct==f[0] or(np.isnan(direct)and np.isnan(f[0])))
                    np.savez_compressed(SERIAL_OUTPUT/('serial-check-%s-%s-%s.npz'%(int(ids[loc[0]]),axis,int(n))),id=np.array(int(ids[loc[0]])),axis=np.array(axis),signal=z[0],serial_frequency=np.array(direct),worker_frequency=np.array(f[0]))
                    assert consistent,dict(id=int(ids[loc[0]]),axis=axis,serial=direct,worker=float(f[0]))
                    serial_checks.append(dict(finite=bool(np.isfinite(direct)),both_nan=bool(np.isnan(direct)and np.isnan(f[0])),exact_consistent=consistent,id=int(ids[loc[0]]),axis=axis,worker_frequency=float(f[0]),serial_frequency=direct))
    for axis in ['x','y']:
        q=result['Q'+axis]
        result['valid_'+axis]=np.isfinite(q)&(q>16./counts)&(q<4-16./counts)&(result['coherence_'+axis]>.35)&(abs(q-result['phase_Q'+axis])<.05)
    CURRENT['events']=events;CURRENT['serial_checks']=serial_checks
    assert not any(x['type']=='exception'for x in events),events[:5]
    return pd.DataFrame(result)
