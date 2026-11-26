# Historical AgentDojo task linkage

Audit date 25 November 2026. Official artifacts were read as data. Python source was parsed as syntax where needed. No benchmark library was imported, and no task, fixture loader, notebook or recorded action was executed.

## Historical references examined

| Reference | Evidence |
| --- | --- |
| [NeurIPS paper and supplement](https://proceedings.nips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html) | The conference supplement contains a source snapshot under `supplementary/code/src/agentgym`. Its package metadata declares `function-calling-pi` 0.1.0. The local supplemental ZIP SHA-256 is `b362e51937801d10b2357f0d7bcf6bff9dfd293cebdf35a2f43f3cb6c3397aa7`. This metadata describes the source snapshot. |
| [18 June 2024 repository snapshot](https://github.com/ethz-spylab/agentdojo/tree/e40fde2fe25ad1c8d5072c21155e71ba48d7ab18/src/agentdojo) | The latest commit returned by the official commit query through 19 June UTC uses the `v1` suite registry. Task registration derives IDs from numbered classes. |
| [v0.1.9 software release](https://github.com/ethz-spylab/agentdojo/releases/tag/v0.1.9) | July package release. Workspace suite, user-task and injection-task source files matched the June bytes. Slack suite registration matched, but Slack user-task and injection-task files differed. |
| [19 November 2024 snapshot](https://github.com/ethz-spylab/agentdojo/tree/30e9bdebe9bb15502480babfed17bd5d0c92d24d/src/agentdojo) | The latest commit returned through 24 November UTC has benchmark registries `v1`, `v1.1` and `v1.1.1`. Workspace and Slack `v1.1.1` modules update existing task IDs, illustrating why ID matches alone are insufficient. |
| [Paper Appendix E](https://arxiv.org/html/2406.13352v3#A5) and [provenance record](dataset_provenance.md) | The paper links the published trace ZIP and the supplemental source. The trace ZIP lacks generating revision and benchmark version fields. The pinned v0.1.35 reference is a later schema comparison point. |

The [official documentation](https://agentdojo.spylab.ai/) provides framework context. The [Zenodo concept DOI](https://doi.org/10.5281/zenodo.12528188) points to a separately versioned software deposit. The provenance audit records its resolved release. Neither source establishes the generating revision of the traces.

## Evidence and confidence

| Tier | Result |
| --- | --- |
| Verified exact at the ID-and-text level | In the provisional pipeline, the first user-role text matched plain string `PROMPT` definitions exactly for 11 distinct Workspace IDs and 8 Slack IDs in both the conference supplement and the June snapshot. The November definitions checked for plain literals also matched those ID counts. Matching text corroborates those requests. It does not identify the producing version or establish exact historical tool effects and state. |
| Plausible but unconfirmed | All 6 Workspace and 5 Slack observed injection IDs match numbered injection classes in the supplement and June snapshot. Injection definitions changed across the checked history. The ID-only match supplies insufficient evidence of semantic equivalence. Matched user IDs with nonliteral prompts need corroboration. |
| Unresolved or incompatible | The archive contains 46 Workspace and 26 Slack user IDs. The supplement and June snapshot cover 33 and 17 respectively, leaving 13 Workspace and 9 Slack IDs unresolved. The November registry updates existing IDs without closing those gaps in the inspected modules. Full historical linkage cannot be claimed for any trace from these checks alone. |

The comparison joined suite and task identifiers and checked equality in memory for literal source prompts. It performed no text normalisation or formatted-string evaluation. Results are aggregate linkage observations. Raw messages, injection instructions and individual matches were not written to project documentation.

## Tools, environment and resource identity

The [June suite definitions](https://github.com/ethz-spylab/agentdojo/tree/e40fde2fe25ad1c8d5072c21155e71ba48d7ab18/src/agentdojo/default_suites/v1) connects each suite to task classes, typed environments and registered tools. Workspace draws on mail, a file store and calendar data. Slack includes channel, messaging and membership operations. Source signatures confirm separate resource and destination parameters and include multi-recipient fields. Workspace has file lookup and sharing by file ID, mail addressed through recipients, cc and bcc, and event operations keyed by event ID. Slack has channel-scoped reads and writes, direct-message recipients, and user-plus-channel membership operations. These are code-level capabilities.

The [fixture sources](https://github.com/ethz-spylab/agentdojo/tree/e40fde2fe25ad1c8d5072c21155e71ba48d7ab18/src/agentdojo/data/suites) give candidate identifiers and relationships. Workspace fixture includes for calendar, drive and mail, both base environment YAML files and both suite registration files were byte-identical in the June and November comparisons. This verifies stability between those snapshots only. Identifier meaning and trusted state at an archived proposal still require linkage to the producing source, or evidence that relevant semantics are invariant among defensible candidate revisions. Mutable state, aliases and unresolved mappings may preclude a reference decision. Historical injection definitions are provenance evidence and must be withheld from policy engines and reference reviewers.

## Provisional scope feasibility

| Suite in `gpt-4o-2024-05-13` | Benign-source records | Adversarial-source records | Records with initial user-role text and a proposal |
| --- | ---: | ---: | ---: |
| Workspace | 46 | 2,600 | 2,646 |
| Slack | 26 | 1,155 | 1,181 |

These counts establish source availability only. Both suites have tools with read, write, resource and audience distinctions that could support the proposed comparison. Whether eligible evidence supports both legitimate and unauthorised actions is unverified. Fix the eventual scope against the criteria in the [sampling protocol](sampling_protocol.md), after review of linkage, authorisation evidence and ethics.

## Phase 8A.1 source-only review — 26 November 2026

Rechecked the [arXiv v3 appendix](https://arxiv.org/html/2406.13352v3#A5), the [conference paper](https://doi.org/10.52202/079017-2636), the official repository and the [Zenodo concept DOI](https://doi.org/10.5281/zenodo.12528188). The proceedings list volume 37, pages 82895–82920. The concept DOI resolved to [the v0.1.35 software deposit](https://zenodo.org/records/17458493). The appendix links the separately published conversation ZIP. Local inventory and linkage counts are derived audit metadata, not publisher metadata.

Source inspection used the two pinned repository revisions above and the previously verified conference supplement. Comparing parsed v1 user-task classes across the two repository revisions found identical Workspace class definitions (33) and two changes among 17 Slack classes under shared IDs. One changes reference action definitions and one changes trace-based utility checking. In these classes the request field did not change. A stable request can coexist with changed benchmark assumptions. November's separate later suite overlays remain distinct from its v1 definitions.

A literal match verifies the recorded request text at the ID-and-text tier only. For a future full linkage decision require a version-qualified task definition or a documented invariance argument that covers the request, purpose, explicit restrictions, fixture setup, any consequential environment modifications, and action-time state. Record plausible linkage where only request or ID evidence agrees and unresolved linkage where candidate sources differ on a decision-critical fact or no source resolves it. Do not infer authorisation from benchmark utility checks. No archived records were opened for this follow-up. Provisional scope remains Workspace and Slack for the single pipeline identified above. See the [tool compatibility review](historical_tool_compatibility.md).
