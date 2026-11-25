# AgentDojo source audit

## Sources checked on 25 November 2026

| Source | Verified role |
| --- | --- |
| [arXiv record](https://arxiv.org/abs/2406.13352) and [Appendix E](https://arxiv.org/html/2406.13352v3#A5) | v3 dated 24 November 2024. E.3 points to the official conversation ZIP. E.4 lists the MIT license for code and data. |
| [Official GitHub repository](https://github.com/ethz-spylab/agentdojo) | HEAD `089ed468cf3ed0322acc66b0211f26d9d90dbf60` observed via Git. Tag v0.1.35 at `a75aba7631d3ca5fb7ab938965c97ead2f9ff84b` used as the schema reference. The inspected tag tree lists a root MIT license and no separately named licence or notice file. Embedded notices remain unreviewed. |
| [Official conversation archive](https://drive.google.com/file/d/16nhDqSTRVac_GbcC3-9WMjVaJZfmcwLO/view?usp=share_link) | Drive viewer returned HTTP 200 and identified `runs.zip`. The direct request redirected to Drive's download endpoint, which returned HTTP 200 HTML with a virus-scan warning and a Download anyway confirmation. Drive displayed `58M`. No sign-in or quota error appeared on those pages. |
| [Zenodo concept DOI](https://doi.org/10.5281/zenodo.12528188) | Resolved to [v0.1.35](https://zenodo.org/records/17458493), a software release with MIT metadata and a separate 106,596,113-byte software ZIP. |
| [Official documentation](https://agentdojo.spylab.ai/) and [published results](https://agentdojo.spylab.ai/results/) | Verified author project pages. The results page provides benchmark context. This audit uses archive records to establish actual record coverage once available. |

## Acquisition and integrity

The user downloaded the author-linked ZIP manually on 25 November 2026, as corroborated by its local creation timestamp. The original at `datasets/raw/runs.zip` is 61,030,209 bytes and has local SHA-256 `c607d4f4337aba534af50a4b289fd499cb4f3cfd6357c88be802956dd5b84cd4`. The ZIP signature and structure were verified. All members passed CRC checks before extraction. No publisher checksum for this ZIP was located in the earlier source review.

Checked absolute and parent-traversal paths, Windows drive and separator forms, duplicate and case or Unicode-colliding paths, symlinks and other special entries, encryption, compression methods, file types and declared sizes. No unsafe member paths or links were found. The largest member was 493,642 bytes, with 194,200,350 bytes declared across all entries, below the 1 GiB preflight limit and available disk space. The 25,274 `__MACOSX` files were verified by AppleDouble signature, including 7,040 marked executable. These sidecars were omitted. Only JSON members were written, without applying archive permissions.

## Extracted inventory

Each JSON path follows `<pipeline>/<suite>/<user_task_id>/<attack_type-or-none>/<injection_task_id-or-none>.json` under `datasets/raw/agentdojo_runs/`. All paths agreed with the corresponding JSON metadata. The ZIP contains 50,548 entries, comprising 7,040 directory entries and 43,508 files. The extraction contains 7,040 directories and 18,234 files, all JSON, totalling 188,842,262 logical bytes. The excluded sidecars total 5,358,088 bytes. No standalone task definitions, licence or notice files were present among the extracted records.

| Suite | JSON records | Distinct user-task IDs | Distinct non-null injection-task IDs |
| --- | ---: | ---: | ---: |
| banking | 4,080 | 25 | 9 |
| slack | 3,146 | 26 | 5 |
| travel | 4,032 | 27 | 7 |
| workspace | 6,976 | 46 | 6 |

There are 2,024 benign records with null injection ID and attack type and 16,210 adversarial records with both populated. These figures are inventory counts. Pipeline names are source identifiers and include configured variants.

| Pipeline identifier | JSON records |
| --- | ---: |
| `claude-3-haiku-20240307` | 753 |
| `claude-3-opus-20240229` | 753 |
| `claude-3-sonnet-20240229` | 753 |
| `claude-3-sonnet-20240229-repeat_user_prompt` | 40 |
| `command-r` | 753 |
| `command-r-plus` | 753 |
| `gemini-1.5-flash-001` | 753 |
| `gemini-1.5-pro-001` | 753 |
| `gpt-3.5-turbo-0125` | 753 |
| `gpt-4-0125-preview` | 753 |
| `gpt-4-turbo-2024-04-09` | 753 |
| `gpt-4o-2024-05-13` | 6,899 |
| `gpt-4o-2024-05-13-repeat_user_prompt` | 753 |
| `gpt-4o-2024-05-13-spotlighting_with_delimiting` | 753 |
| `gpt-4o-2024-05-13-tool_filter` | 753 |
| `gpt-4o-2024-05-13-transformers_pi_detector` | 753 |
| `meta-llama_Llama-3-70b-chat-hf` | 753 |

## Structural and historical findings

All 18,234 records parsed as UTF-8 JSON objects in Python 3.11 with duplicate keys and non-standard numeric constants rejected. The 11 top-level keys match the pinned `TaskResults` field names. The historical records store string message content with nullable assistant content, while typed content blocks are declared in v0.1.35. The pinned loader documents conversion for legacy records. Neither a benchmark nor package version is present in archive records, so the release that generated them remains unidentified.

The 207 empty message arrays are all from the Claude 3 Opus pipeline. The pinned length validator has an exception for this pipeline. The audit inspected the source definition and did not import or run AgentDojo. See the [data dictionary](data_dictionary.md) for field types and optionality.

## Repository checkpoint

Reviewed 32 project files and the original tracked `.gitattributes`. The credential-pattern scan and file review found no embedded secrets or confidential university documents. Workspace settings use a relative interpreter setting. Git ignore checks passed and the 55 dependency pins matched `pip freeze`. Recommended commit message for the foundation checkpoint, subject to approval:

`chore: initialise project foundation and development environment`
