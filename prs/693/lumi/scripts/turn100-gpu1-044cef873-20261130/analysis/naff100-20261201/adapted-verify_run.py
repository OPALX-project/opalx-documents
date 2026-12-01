def verify_run(base, request, job):
    e=job['emittance'];run=base/('emittance-%s/outputs/prod-%s'%(e,job['job']))
    assert (run/'COMPLETED').exists(), 'production incomplete'
    assert (run/'binary.sha256').read_text().split()[0]==request['binary_sha256']
    assert Path((run/'executable-path.txt').read_text().strip()).resolve()==Path(request['executable']).resolve()
    snap=run/'input-snapshot'
    subprocess.run(['sha256sum','--check','SHA256SUMS'],cwd=str(snap),check=True,stdout=subprocess.DEVNULL)
    mapping={'lattice.in':'lattice.in','emittance-%s-particles.dat'%e:'emittance-%s-particles.dat'%e,
      'emittance-%s/reference-path.dat'%e:'reference-path.dat',
      'analysis/emittance-%s-source-labels.npz'%e:'emittance-%s-source-labels.npz'%e,
      'emittance-%s/emittance-%s-prod.in'%(e,e):'benchmark.in',
      'emittance-%s/emittance-%s-prod.json'%(e,e):'case.json'}
    for source,name in mapping.items():
        assert digest(snap/name)==request['inputs'][source], source
    assert digest(run/'benchmark.in')==request['inputs']['emittance-%s/emittance-%s-prod.in'%(e,e)]
    assert digest(run/'case.json')==request['inputs']['emittance-%s/emittance-%s-prod.json'%(e,e)]
    case=json.loads((snap/'case.json').read_text())
    assert case['macroparticles']==131072 and case['max_steps']==1828250 and case['dt_s']==2e-11
    assert case['rf']['gap_count']==2 and case['rf']['voltage_per_gap_V']==60000
    assert case['rms_kinetic_energy_spread_MeV']==.6
    with np.load(str(snap/('emittance-%s-source-labels.npz'%e))) as z:
        labels=pd.DataFrame({k:z[k] for k in ['id','source_row','s_initial_m','Jx_over_eps','Jy_over_eps','delta_E_initial_MeV']})
    labels['reference_id']=labels.id
    labels['id']=labels.source_row
    assert np.array_equal(np.sort(labels.id),np.arange(131072))
    with h5py.File(str(run/'benchmark.h5'),'r') as f:
        g=f[max(f,key=lambda k:int(k.split('#')[-1]))]
        assert np.array_equal(np.sort(g['id'][:]),np.sort(labels.id))
        for key in ['x','y','z','px','py','pz']:assert np.isfinite(g[key][:]).all(),key
        final_time=float(np.ravel(g.attrs['TIME'])[0])
        assert abs(final_time-case['max_steps']*case['dt_s'])<1.1*case['dt_s'], final_time
    log=(run/'run.log').read_text()
    count=re.search(r'TIntegration1\.+\s+n=\s*(\d+)',log)
    assert count and int(count[1])==case['max_steps'], 'integration step count'
    stats=final_statistics(run)
    assert (stats.numParticles==case['macroparticles']).all(), 'particle loss'
    return run,case,labels,stats,final_time
