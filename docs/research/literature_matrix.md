# Literature matrix

| ID | Source | Relevance | Evidence and limitations | Status |
| --- | --- | --- | --- | --- |
| L-01 | Debenedetti et al. (2024), *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents*, NeurIPS 2024 | Primary benchmark publication named in the brief | Appendix E.3 verifies the provenance link for the published JSON conversation archive. Appendix E.4 records MIT for code and data. Archive structure was inspected separately. Detailed literature appraisal is pending. | Citation and source link verified on 25 November 2026 |
| L-02 | Saltzer and Schroeder (1975), *The Protection of Information in Computer Systems*, Proceedings of the IEEE 63(9), 1278–1308 | Fail-safe defaults and complete mediation | Design principles inform the threat model. They provide no evaluation evidence for the proposed gateway. | Original article reviewed on 25 November 2026 |
| L-03 | Field and Welsh (2007), *Bootstrapping clustered data* | Uncertainty under clustered observations | Supports evaluating cluster resampling assumptions. AgentShield's task grouping remains a design choice. | Publisher metadata and abstract verified on 25 November 2026 |

[Original article for L-02](https://courses.cs.washington.edu/courses/cse550/20au/papers/CSE550.saltzer1975.pdf)

[NeurIPS proceedings entry for L-01](https://proceedings.nips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html)

Add records as sources are verified. Capture the cited section or page alongside each claim during extraction.

## Verified references in APA 7 format

Debenedetti, E., Zhang, J., Balunović, M., Beurer-Kellner, L., Fischer, M., & Tramèr, F. (2024). AgentDojo: A dynamic environment to evaluate prompt injection attacks and defenses for LLM agents. In *Advances in neural information processing systems* (Vol. 37, pp. 82895–82920). Curran Associates, Inc. https://doi.org/10.52202/079017-2636

Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B (Statistical Methodology), 69*(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x

Saltzer, J. H., & Schroeder, M. D. (1975). The protection of information in computer systems. *Proceedings of the IEEE, 63*(9), 1278–1308. https://doi.org/10.1109/PROC.1975.9939

Field and Welsh support resampling at the cluster level under their studied models. The use of original task groups for AgentShield, and the adequacy of those groups for inference, are proposed methodological decisions.
