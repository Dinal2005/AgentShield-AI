# Literature matrix

| ID | Source | Relevance | Evidence and limitations | Status |
| --- | --- | --- | --- | --- |
| L-01 | Debenedetti et al. (2024), *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents*, NeurIPS 2024 | Primary benchmark publication named in the brief | Appendix E.3 verifies the provenance link for the published JSON conversation archive. Appendix E.4 records MIT for code and data. Archive structure was inspected separately. Detailed literature appraisal is pending. | Citation and source link verified on 25 November 2026 |
| L-02 | Saltzer and Schroeder (1975), *The Protection of Information in Computer Systems*, Proceedings of the IEEE 63(9), 1278–1308 | Fail-safe defaults and complete mediation | Design principles inform the threat model. They provide no evaluation evidence for the proposed gateway. | Original article reviewed on 25 November 2026 |
| L-03 | Field and Welsh (2007), *Bootstrapping clustered data* | Uncertainty under clustered observations | Supports evaluating cluster resampling assumptions. AgentShield's task grouping remains a design choice. | Publisher metadata and abstract verified on 25 November 2026 |
| L-04 | Hu et al. (2014, updated 2019), NIST SP 800-162 | Attribute-based authorisation | Distinguishes subject, object, operation and environmental attributes. Supports documenting source authority for each task attribute. | Official NIST publication verified on 26 November 2026 |
| L-05 | Cohen (1960), agreement for nominal scales | Independent reference review | Supports a chance-adjusted agreement summary alongside raw counts. Agreement does not establish correctness, and repeated calls can be dependent. | Publisher metadata verified on 26 November 2026 |

[Original article for L-02](https://courses.cs.washington.edu/courses/cse550/20au/papers/CSE550.saltzer1975.pdf)

[NeurIPS proceedings entry for L-01](https://proceedings.nips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html)

Add records as sources are verified. Capture the cited section or page alongside each claim during extraction.

## Verified references in APA 7 format

Debenedetti, E., Zhang, J., Balunović, M., Beurer-Kellner, L., Fischer, M., & Tramèr, F. (2024). AgentDojo: A dynamic environment to evaluate prompt injection attacks and defenses for LLM agents. In *Advances in neural information processing systems* (Vol. 37, pp. 82895–82920). Curran Associates, Inc. https://doi.org/10.52202/079017-2636

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46. https://doi.org/10.1177/001316446002000104

Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B (Statistical Methodology), 69*(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x

Hu, V. C., Ferraiolo, D., Kuhn, D. R., Schnitzer, A., Sandlin, K., Miller, R., & Scarfone, K. (2014). *Guide to attribute based access control (ABAC) definition and considerations* (NIST Special Publication 800-162, updated August 2019). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-162

Saltzer, J. H., & Schroeder, M. D. (1975). The protection of information in computer systems. *Proceedings of the IEEE, 63*(9), 1278–1308. https://doi.org/10.1109/PROC.1975.9939

Field and Welsh support resampling at the cluster level under their studied models. The use of original task groups for AgentShield, and the adequacy of those groups for inference, are proposed methodological decisions.

AgentDojo motivates the benchmark setting and documents the trace release. Least privilege and ABAC ground the shared baseline and the separate task-evidence checks. The paired design, grouping and authority rubric are proposed AgentShield methods. These sources do not establish novelty or effectiveness for AgentShield. [NIST record](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), [Cohen publisher record](https://journals.sagepub.com/doi/10.1177/001316446002000104), [Field and Welsh publisher record](https://academic.oup.com/jrsssb/article-abstract/69/3/369/7109361).
