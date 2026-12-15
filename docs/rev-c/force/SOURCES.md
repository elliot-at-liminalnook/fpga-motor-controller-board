# Evidence for force control

**Keep measured results separate from model inputs.** Consult the linked sections for methods, coverage and alternative interpretations. File hashes identify the copies inspected. They do not certify manufacturer claims. Research copies stay in the ignored `docs/datasheets/revc/force/` directory. Measurements in these references belong to the named groups.

## Force measurement and error

Reviewed December 15, 2026. [Metrology results](METROLOGY.md) and [clamped joint](CLAMP.md).

| Origin | Edition or location | Use and limit | Local name and SHA-256 |
|---|---|---|---|
| NIST [Guide to the SI, SP 811 Appendix B.9](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9) | Force conversion table, kilogram-force | Divide 9.80665 N by 1,000. A gf expresses force independent of local gravity. | Web table |
| [J. Falco, K. Van Wyk and E. Messina, NIST SP 1227 draft](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.1227-draft.pdf) | October 2018, §10, Figs. 28–30 and Table 5 | Reference stand, test protocol and original errors. Draft method. | nist1227.pdf `22c727eb23adaa01a9c887370c918a09fd47e65a48d8c02df2ae8caad1e5d710` |
| [NIST finger force archive](https://www.nist.gov/system/files/documents/el/isd/Finger-Force-Tracking.zip) | Public ZIP named in §10.2.6. Hand 1, 40 files in 20 pairs. | New statistics from measured records. Timing offsets unknown. No original files bundled. | nistforce.zip `4477ee4fc5977cc9aae8ec430a87e915e4048ed9a4e04dac985f24a0037e5950` |
| [J. Kim et al., High-Speed, Scalable Sensor Readout for Dexterous Robotic Hands via Shift-Register Multiplexing](https://arxiv.org/pdf/2605.01434v2) | v2, Oct 25, 2026. §III B, Fig. 6 and p. 8 tactile pinching | External reference for indentation and onboard estimate during grasp. | eth-sipo.pdf `17a50613cc82f4465713955807ac47d191b7f3ecf14a8eded9aad195a0ae64da` |
