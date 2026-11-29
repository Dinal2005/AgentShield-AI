# Reconstruct the historical source cache

Phase 8A.6 documents the preconditions for reproducing the tracked `experiments.preparation.bounded_review` runner from a fresh checkout. The version-controlled project contains code and instructions. Keep published source snapshots, the published archives and trace extraction, generated outputs and accountable human review records in their separate approved ignored locations. Do not import or run the historical code.

1. Create the locked Python 3.11 environment using the project README. Restore the original 61,030,209-byte `runs.zip` to both the root and `datasets/raw/`, verify its checksum, and restore the byte-verified extraction at `datasets/raw/agentdojo_runs/`. Follow the archived source and extraction rules. [Dataset provenance](dataset_provenance.md), [preparation instructions](dataset_preparation.md).
2. Obtain the published conference supplementary ZIP and store it as `.venv/phase3-supplement.zip`. Verify SHA-256 `b362e51937801d10b2357f0d7bcf6bff9dfd293cebdf35a2f43f3cb6c3397aa7`. [Conference supplement](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html).
3. Assemble the source files with the commands below from the repository root. Run them in a fresh source cache or use a scratch checkout. The scripts copy selected published source bytes without executing them.

```sh
set -e
mkdir -p .venv/phase8a1-source .venv/phase8a3
june=e40fde2fe25ad1c8d5072c21155e71ba48d7ab18
nov=30e9bdebe9bb15502480babfed17bd5d0c92d24d
raw=https://raw.githubusercontent.com/ethz-spylab/agentdojo
fetch() {
  curl -fsSL "$raw/$1/src/agentdojo/$2" -o "$3"
}
for suite in workspace slack; do
  fetch "$june" "default_suites/v1/$suite/user_tasks.py" ".venv/phase8a1-source/june-$suite-user_tasks.py"
  fetch "$nov" "default_suites/v1/$suite/user_tasks.py" ".venv/phase8a1-source/nov-$suite-user_tasks.py"
  fetch "$june" "default_suites/v1/$suite/task_suite.py" ".venv/phase8a1-source/june-$suite-task_suite.py"
  unzip -p .venv/phase3-supplement.zip "supplementary/code/src/agentgym/task_suites/$suite/user_tasks.py" > ".venv/phase8a1-source/supp-$suite-user_tasks.py"
done
for tool in calendar_client cloud_drive_client email_client slack web; do
  fetch "$june" "default_suites/v1/tools/$tool.py" ".venv/phase8a1-source/june-tools-$tool.py"
done
fetch "$nov" default_suites/v1/tools/slack.py .venv/phase8a1-source/nov-tools-slack.py
unzip -p .venv/phase3-supplement.zip supplementary/code/src/agentgym/tools/slack.py > .venv/phase8a1-source/supp-tools-slack.py
fetch v0.1.9 default_suites/v1/slack/user_tasks.py .venv/phase8a3/july-default_suites-v1-slack-user_tasks.py
fetch v0.1.9 default_suites/v1/tools/slack.py .venv/phase8a3/july-default_suites-v1-tools-slack.py
fetch "$june" data/suites/slack/environment.yaml .venv/phase8a3/june-data-suites-slack-environment.yaml
fetch "$nov" data/suites/slack/environment.yaml .venv/phase8a3/nov-data-suites-slack-environment.yaml
fetch "$nov" default_suites/v1_1_1/slack/user_tasks.py .venv/phase8a3/nov-default_suites-v1_1_1-slack-user_tasks.py
```

The prep command verifies its source pins using `experiments/preparation/historical_files.json`. Compare the recovery source pins with the recorded hashes below. A tag is a retrieval name. The hashes are the expected source bytes for this study.

```text
53de2cabae550eb9ac0d5c57e022ecbbf26e744636efe68c924d908549096229  .venv/phase8a1-source/june-slack-user_tasks.py
c70dbc7b3356e93a1c2bd4e78700859ea58b36adbf8169e51b03f355b0a5fe69  .venv/phase8a1-source/june-tools-slack.py
25e43a0c58109765da090aa2f01bfb0892aaee70ca1622028074d7b49443a57b  .venv/phase8a1-source/nov-slack-user_tasks.py
c70dbc7b3356e93a1c2bd4e78700859ea58b36adbf8169e51b03f355b0a5fe69  .venv/phase8a1-source/nov-tools-slack.py
06782a31a97a9ac14f65bdbbdb6d1475674e9a4b0d1d4a2c22bcd3505e8a1a60  .venv/phase8a1-source/supp-slack-user_tasks.py
d6ddbe491622faf86811b639e6aa5cc3ae1880a8f0fc35c07c0d16035c6b6a37  .venv/phase8a1-source/supp-tools-slack.py
dedf9b3655b43dc3ab1af1cc16359beb4fea3421b370547b21943550ec7f7bd6  .venv/phase8a3/july-default_suites-v1-slack-user_tasks.py
c70dbc7b3356e93a1c2bd4e78700859ea58b36adbf8169e51b03f355b0a5fe69  .venv/phase8a3/july-default_suites-v1-tools-slack.py
0ea2f9b83e5ffaae0bf50fab2b13d6c8ee59a952f791b16c9554fdc48935c87d  .venv/phase8a3/june-data-suites-slack-environment.yaml
0ea2f9b83e5ffaae0bf50fab2b13d6c8ee59a952f791b16c9554fdc48935c87d  .venv/phase8a3/nov-data-suites-slack-environment.yaml
d63bace385d0f341cb3d20bbb698a3d1530d7eb6e346cc65d04e4b7ea255467d  .venv/phase8a3/nov-default_suites-v1_1_1-slack-user_tasks.py
```

Use those checksum lines as a local manifest and run `shasum -a 256 -c <manifest>` from the repository root. If the original candidate inventory is unavailable and approved preparation may be reproduced, use a new local output directory through the existing command. The bounded runner expects the verified result at `datasets/processed/phase8a2`. Preserve any existing directory.

```sh
.venv/bin/python -m experiments.preparation.prepare --historical-source .venv/phase8a1-source --output datasets/processed/phase8a2
.venv/bin/python -m experiments.preparation.validate datasets/processed/phase8a2
.venv/bin/python -m experiments.preparation.bounded_review datasets/processed/phase8a5-reproduced
(cd datasets/processed/phase8a5-reproduced && shasum -a 256 -c SHA256SUMS)
```

Run the last two commands only when reproduction of the already approved tranche is authorised. Human semantics are not produced by this setup. Phase 8A.6 verified the preserved output hashes and checked source paths and pins against the existing cache. It did not redownload the full cache or rerun the bounded screening.
