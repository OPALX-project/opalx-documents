# External-field profile: one GPU, 50 pi mm mrad

Build 24145109 and profile 24145110 COMPLETED 0:0; all 19 HIP test launches and unchanged RF/retention/longitudinal gates passed. 131072 particles, 22854 steps / 1.250048 turns. Timers enabled; no skips implemented.

External fields 843.2 s/turn, 76.7% of mainTimer 1100.0 s/turn. Largest components:

| Cost | s/turn | % external |
|---|---:|---:|
| Fringe derivatives |351.3|41.7%|
| FFA allocation + release |266.1|31.6%|
| Particle frame transforms |111.2|13.2%|
| Candidate selection |22.9|2.7%|

Alternate inclusive views: zero-field FFA calls 230.6 s/turn (27.4% external); monitor pass 72.3 s/turn (8.6%). These overlap the component table, but are disjoint from each other. They account for 303.0 s/turn of profiled work (27.5% total); actual clean-run savings must be measured after implementation. Fences add overhead. No kernel-model-specific Enge/Tanh time fraction is claimed.

The parent directory’s profile-validation.json and ranking/ contain native data and physics comparisons. The summary/ folder holds the detailed peer-group figure, CSV and JSON. Parent/child groups overlap and must not be summed. Source fingerprint 99dc2ea2c4cae7ab5597f20c1654b482b55820269201723b3803f9f74c151da7; binary SHA 24162dbc974d5b42bb1649b2c23ed38a2bf5a2d9023e1afa67d8657e6969da51.

Local reproduction/evidence README: /Users/adelmann/git/opalx/output/prab-external-timers-20261130/lumi-profile/README.md. 77 producer file hashes and 30 raw-data references checked. Native source/input/dependency manifests preserved at campaign root.
