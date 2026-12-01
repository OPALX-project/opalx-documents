def longitudinal_checks(run,case,labels,out,e):
    T=1./case['rf']['frequency_Hz'];s0=probes(run/'station-0.h5')
    s0['reference_turn']=np.rint(s0.time/T).astype(int)
    common=s0.loc[s0.reference_turn==99].copy()
    assert len(common)==len(labels) and np.array_equal(np.sort(common.id),np.sort(labels.id))
    common['s_m']=-BETA*C*(common.time-99*T);common['dE_MeV']=common.E_MeV-300.
    m=moments(common.s_m,common.dE_MeV)
    check_range(m['sigma_s_m'],TOLERANCES['sigma_s_m'],'turn99 sigma_s')
    check_range(m['sigma_E_MeV'],TOLERANCES['sigma_E_MeV'],'turn99 sigma_E')
    assert abs(m['mean_s_m'])<TOLERANCES['centroid_s_abs_m']
    assert abs(m['mean_dE_MeV'])<TOLERANCES['centroid_E_abs_MeV']
    fig,ax=plt.subplots(1,2,figsize=(9.6,3.8),constrained_layout=True)
    for axis,s,de,title in [(ax[0],labels.s_initial_m,labels.delta_E_initial_MeV,'Initial'),
                            (ax[1],common.s_m,common.dE_MeV,'Common station, turn 99')]:
        h=axis.hexbin(s,de,gridsize=90,mincnt=1,bins='log',cmap='viridis',rasterized=True)
        axis.set(xlim=(-6.2,6.2),ylim=(-2.5,2.5),xlabel='s [m]',ylabel=r'$\Delta E$ [MeV]',title=title)
    fig.colorbar(h,ax=ax[1],label='Particles per bin');fig.suptitle(r'%s $\pi$ mm mrad, RF production'%e)
    for ext in ['png','pdf']:fig.savefig(out/('longitudinal.'+ext))
    plt.close(fig)
    gaps=[]
    for j,before_idx in enumerate([0,4]):
        center=probes(run/('rf-gap-%s.h5'%j))
        assert np.array_equal(np.sort(center.id.unique()),np.sort(labels.id))
        before=s0 if j==0 else probes(run/'station-4.h5')
        # Complete same physical revolution for both gaps; no leading/trailing pass mixing.
        cycle=np.rint(before.time/T-(.5 if j else 0)).astype(int)
        before=before.loc[cycle==98]
        after=probes(run/('station-%s.h5'%(before_idx+1)))
        block=bracket(before,center,after)
        assert len(block)==len(labels)
        phi=np.angle(np.exp(1j*(2*np.pi*case['rf']['frequency_Hz']*block.time_center+case['rf']['phase_offsets_rad'][j])))
        fit=linregress(np.sin(phi),block.E_after-block.E_MeV)
        mean=float(np.angle(np.mean(np.exp(1j*phi))));sigma=float(np.std(np.angle(np.exp(1j*(phi-mean)))))
        voltage=float(1000*fit.slope)
        check_range(voltage,TOLERANCES['fitted_voltage_kV'],'RF voltage')
        check_range(sigma,TOLERANCES['phase_sigma_rad'],'RF phase sigma')
        assert abs(mean)<TOLERANCES['phase_mean_abs_rad'] and 1000*fit.stderr<TOLERANCES['voltage_standard_error_max_kV']
        gaps.append(dict(gap=j,particles=len(block),total_crossings=len(center),reference_cycle=98,
            voltage_kV=voltage,standard_error_kV=float(1000*fit.stderr),phase_mean_rad=mean,
            phase_sigma_rad=sigma,fit_R_squared=float(fit.rvalue**2)))
    common[['id','s_m','dE_MeV']].to_csv(out/'longitudinal-turn99.csv.gz',index=False)
    return dict(common_reference_turn=99,moments=m,rf_gaps=gaps)
