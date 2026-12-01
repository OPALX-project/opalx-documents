# Injector 2 at 2 MeV — task state

User: RF focusing does not explain870keVinstability; suspectsfieldbump; try2MeV. Treatbumpasuserhypothesis,nocauseestablishedbyearliersearch. Goal: freshCOF/MATCHat2MeVusingoriginalfullSYM1BSCALE1map,unchangedacceptancetolerances; nativeone-turnmatchedtracking; MPI1/2plusDT/FDrefinement; inspectorbitfieldregionwithoutchangingmap/source. No commits/pushesrequested. NoPython; onlyinputfilesunder~/git/rings/match-test,newcaseinjector2-2mev; notes/scripts/logshereoutsideunit_tests. AlllocalMDunderopalx-documents/prs/693.

Sourceclean /Users/adelmann/git/opalx-match ate7d1fe5d4,694branch,notpushed.No sourcechangesplanned. Prior2MeVMATCHfoundin../injector2-energy-descent-20261129/runs/e2000p0000-keV-7: R30=.548946587133098m,Pr−.0126373427806572p/(mc),Qx1.219487220834,Qy1.358975635229. PriororiginRseed.865,x−.3160534; newcasecanretainsectionRseed.392andadjustx=.156946587133098 forunchangedphysicalfieldcentre0. Energy2MeV,protonrestmass938272088.16eV. BaseDT50ps,FD1um/1e-7mc,current870controlsXTOL/PTOL1e-10,rank/defaultMATCHthresholdsunchanged; TRACK10ps,N256,modeemittances2e-6/7e-6m,SIGMAZ1mm,SIGMAPZ=bg*1e-5. FullmapSHA b57d553a528b24b2584944a9003ca5a8c5d946b56b11171aad24791d9dba19f7.

Plan: prepare4-5wellformattedinputsconsistentwith5MeV/870cases; nativeCOF/MATCH1/2,independentDT/2FD/2; nativeone-turn1/2retainingparticlechargeandIDs; comparemapradialregions/gradientsat870/2MeVwithoutcausalclaim; reportvalidationsandrunpath. Status: readingexistinginputs/resultsandpreparingcase.

## Validation completed

New input-only examplecreatedin~/git/rings/match-test/injector2-2mev(7.infiles;mapsharedunchangedfieldmap). Nativebase1/2COF/MATCHpass;JSONidentical. R30=.5489465871330982m,Pr−.012637342780657156,Qx1.219487220258763,Qy1.358975635166487. MATCHperiodicresidual3.100686957e-10,symplectic6.391078372e-10(defaultlimits1e-7);DT/2andFD/2bothpass,relativecovariancechanges1.77e-10/1.41e-9.

Matchedone-turnandseparatereference1/2ranksallpass:256finiteuniqueIDs,full1pCcharge.One-turnparticleDT10psreferencepositionreturnerror1.29709155e-7m;DT5psrefinement7.223679995e-9m;noformalorderclaim.All10nativejobscompleted(exit0). analyze-validation.mjs usesh5dump(full17digits)withoutPython,validation.json+particleJSONs. verify-results.mjs checksnativeoutcomes,unchangedtolerances/MATCHlimits,charge/IDs/finite,rankJSONidentity,originalinputsandmaphash. Initiallydiagnosticcovariancenormhelperreturnednull(array-powerbug),fixedandallnumbersfinite;plotfirsttriedold/usr/localgnuplotmissingcairo,switchedinstalled/opt/homebrew/bin/gnuplot. No productionchanges.

Field-region.cpp(currentunmodifiedreader,independentpolarRK4samplingfromnativeCOFseeds)shows870orbitR.291539–.514690m,2MeVR.536661–.680575m. Originalmapphi0profilehaslocalizedbump~.36m(~2.05T);2MeVorbitliesbeyonditsradialregion. Actualsampledfieldmax8701.7127Tvs2MeV1.0596T. Supportsbumpinterpretationwithoutprovingcausalitybyfieldremoval. Fieldgradienttablechannelmax44.12vs1.496T/m;don'tconflatewithderivativeofbilinearF. Plotfield-regions.png/pdfcreatedwithGNUplot;PNGvisuallycheckedclear. C++orbittraceisdiagnostic,notclaimednativeparticletracking.

Next: writeconciseresultsreportwithrunnableexamplepath,plotandverificationnumbers;finalgitstatus/nosourcechanges,thenrespondsuccess2MeVandfieldbumpevidence. No commits/pushesrequested. Reapcompleted sessions24485(native8),59216(fielddiag),49813(trackrefinement);44920plotalreadyreaped. No taskprocessstillrunning.

## Completed

RESULTS.md final, field-regions.png visually reviewed and vectorPDFavailable; validation.json/verification.json/provenance.json saved. 16diagnosticchecks passed; all10nativejobs exit0. Sourcegitstatusclean; no code/map/oldinput/tolerancechanges,no commits/pushes. New7.infiles only under rings/match-test/injector2-2mev. Alltaskprocessescompleted/sessionsreaped. FullCOFandMATCHJSONidentical1/2ranks. FiniteparticlecloudsdifferacrossMPIbecauseexistingsamplerseed=Options.seed+100*rank;notanMPItrajectory-equivalenceclaim. Bothsizesretain256finiteuniqueIDsandfullcharge. Referencepositions/timeidenticalacrossranks. Per-particlecomparisonmetadataadjustedtoavoidunit-mixingnormandtoclarifyrank-dependentMCsampling.

User-facing result:2MeVpassesCOF/MATCH/one-turn1/2MPI;R30=548.946587mm,Qx1.21948722,Qy1.35897564,periodicres3.10e-10(default1e-7). Fieldbump0degnear.36m2.05T;2MeVorbit536.661–680.575mmavoidslow-radialregionwhere870branch291.539–514.690mmruns. Consistentwithbumphypothesis,nocausalremovaltestclaimed. Finalprovidenewinputpathandfigure/reportlinks. No requiredworkremains.
