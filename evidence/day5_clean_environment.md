Publication note: This is a sanitized copy of the original Day 5 verification report. Known machine-specific paths have been generalized without changing recorded technical results. The original report is preserved separately.

# Day 5 clean-environment verification

16 December 2026 • Ironhack Week 3, Project 1 • Offline verification passed

All 151 existing tests passed in 10.54 seconds with no skips, failures or additional manual dependency installs. The complete activated shell command took 13.42 seconds including startup. The transcript follows below. No live application calls were made.

## Isolation and platform

- Original commit and detached checkout at a9bc7689e37f4e68453ef832b14b8f1d98454ed9
- Checkout at <verification-workspace>
- New Conda environment at <conda-prefix>/envs/hospital-feedback-verify
- Darwin x86_64, Conda osx-64. macOS 13.7.8 build 22H730 from sw_vers. Python platform.platform() reported macOS-10.16-x86_64-i386-64bit. Both observations are retained.
- The new name was absent from the initial Conda listing. Conda installed Python from defaults in a new environment without cloning. The checkout fetched only the committed snapshot via a local depth-one Git fetch. No original untracked configuration files were copied.
- Pip installed 32 distributions in one command from the unchanged requirements, including all eight direct pins. No additional packages were installed manually. The test shell started with an empty inherited environment, an isolated HOME and user site packages disabled. Tests used the existing local mock, synthetic fixtures and temporary credentials.

## Commands executed

The first block ran from the original project root. The generated directory name below is specific to this run.

```bash
git rev-parse --verify 'a9bc768^{commit}'
git rev-parse HEAD
git ls-tree -r --name-only a9bc768
conda env list
uname -sm
sw_vers
command -v conda
mktemp -d /private/tmp/hospital-feedback-day5.XXXXXXXX
<conda-prefix>/bin/conda create --name hospital-feedback-verify python=3.11.13 --no-default-packages --yes --quiet
git init -q <verification-workspace> && git -C <verification-workspace> fetch --no-tags --depth=1 "$PWD" a9bc7689e37f4e68453ef832b14b8f1d98454ed9 && git -C <verification-workspace> checkout --detach FETCH_HEAD && git -C <verification-workspace> rev-parse HEAD && git -C <verification-workspace> status --short && cat <verification-workspace>/requirements.txt
```

The following commands ran from <verification-workspace>.

```bash
env -i HOME=<verification-directory> PATH=<conda-prefix>/envs/hospital-feedback-verify/bin:/usr/bin:/bin python -m pip --isolated install --no-cache-dir --disable-pip-version-check -r requirements.txt
env -i HOME=<verification-directory> PATH=<conda-prefix>/bin:/usr/bin:/bin PYTHONNOUSERSITE=1 /bin/bash --noprofile --norc -c 'source <conda-prefix>/etc/profile.d/conda.sh && conda activate hospital-feedback-verify && python -c "import os,sys,platform,importlib.metadata as m; print(platform.platform(),os.environ[\"CONDA_DEFAULT_ENV\"],sys.version,sys.executable,sys.prefix); assert sys.version_info[:3]==(3,11,13) and sys.prefix==os.environ[\"CONDA_PREFIX\"]==\"<conda-prefix>/envs/hospital-feedback-verify\"; pins=open(\"requirements.txt\").read().splitlines(); assert len(pins)==8 and all(m.version(p.split(\"==\")[0])==p.split(\"==\")[1] for p in pins); print(\"8 direct pins matched\")" && python -m pip check'
env -i HOME=<verification-directory> PATH=<conda-prefix>/bin:/usr/bin:/bin PYTHONNOUSERSITE=1 /bin/bash --noprofile --norc -c 'source <conda-prefix>/etc/profile.d/conda.sh && conda activate hospital-feedback-verify && python -m pytest tests/ -v'
```

## Environment and pip check output

```text
macOS-10.16-x86_64-i386-64bit hospital-feedback-verify 3.11.13 (main, Jun  5 2025, 08:14:07) [Clang 14.0.6 ] <conda-prefix>/envs/hospital-feedback-verify/bin/python <conda-prefix>/envs/hospital-feedback-verify
8 direct pins matched
No broken requirements found.
```

## Errors and warnings

The initial sandboxed conda env list emitted five sysctl permission warnings but returned the environment list and exit status 0. Environment creation, checkout, pip installation, version assertions, pip check and pytest completed with exit status 0. No verification failure or corrective package change occurred.

## Preservation checks

Before and after fingerprints matched exactly. The index fingerprint covers Git stage entries. The two content fingerprints cover relative tracked paths and files, and original environment paths with file contents or symlink targets. This includes all tracked sources, examples, evidence and the duplicate journal. Timestamps and ignored files were outside the comparison. Private configuration and editor settings were left untouched.

```text
Before
HEAD a9bc7689e37f4e68453ef832b14b8f1d98454ed9
index tree entries f7179bbf01137bdc8f0ab325203793fd1a3bad0d6b710489881a4cee80e594a4
tracked contents (25, '96f2acf74b7fc2b2bfa74361e7d007b30e49cbc170f09968e41e2601351e222a')
original environment (15407, '0e64d379647fbef86feb9640b61fe96530af56b4a95361d0075e036fc5253dd5')
After
HEAD a9bc7689e37f4e68453ef832b14b8f1d98454ed9
index tree entries f7179bbf01137bdc8f0ab325203793fd1a3bad0d6b710489881a4cee80e594a4
tracked contents (25, '96f2acf74b7fc2b2bfa74361e7d007b30e49cbc170f09968e41e2601351e222a')
original environment (15407, '0e64d379647fbef86feb9640b61fe96530af56b4a95361d0075e036fc5253dd5')
```

The original tracked diff check returned zero. The following checkout check returned no output.

```bash
git -C <verification-workspace> status --porcelain
```

The same read-only fingerprint command ran twice from the original root.

```bash
python3 -B - <<'PY'
import hashlib,os,subprocess,pathlib
P=pathlib.Path
def git(*a): return subprocess.check_output(['git','--no-optional-locks',*a])
print('HEAD',git('rev-parse','HEAD').decode().strip())
print('index tree entries',hashlib.sha256(git('ls-files','--stage','-z')).hexdigest())
def digest(files):
 h=hashlib.sha256()
 count=0
 for name in sorted(files):
  p=P(name)
  if p.name=='.env':continue
  h.update(str(p).encode()+b'\0')
  if p.is_symlink():h.update(os.readlink(p).encode())
  else:
   with p.open('rb') as f:
    for block in iter(lambda:f.read(1048576),b''):h.update(block)
  count+=1
 return count,h.hexdigest()
print('tracked contents',digest(git('ls-files','-z').decode().strip('\0').split('\0')))
print('original environment',digest(P(root)/f for root,dirs,files in os.walk('<conda-prefix>/envs/hospital-feedback') for f in files if f!='.env'))
PY
```

## Installation transcript

```text
Collecting openai==3.69.1 (from -r requirements.txt (line 1))
  Downloading openai-3.69.1-py3-none-any.whl.metadata (47 kB)
Collecting python-dotenv==1.2.4 (from -r requirements.txt (line 2))
  Downloading python_dotenv-1.2.4-py3-none-any.whl.metadata (29 kB)
Collecting fastapi==0.168.1 (from -r requirements.txt (line 3))
  Downloading fastapi-0.168.1-py3-none-any.whl.metadata (27 kB)
Collecting uvicorn==0.57.0 (from -r requirements.txt (line 4))
  Downloading uvicorn-0.57.0-py3-none-any.whl.metadata (6.8 kB)
Collecting requests==2.34.2 (from -r requirements.txt (line 5))
  Downloading requests-2.34.2-py3-none-any.whl.metadata (4.8 kB)
Collecting pydantic==2.14.4 (from -r requirements.txt (line 6))
  Downloading pydantic-2.14.4-py3-none-any.whl.metadata (143 kB)
Collecting pytest==9.2.0 (from -r requirements.txt (line 7))
  Downloading pytest-9.2.0-py3-none-any.whl.metadata (7.9 kB)
Collecting httpx==0.29.0 (from -r requirements.txt (line 8))
  Downloading httpx-0.29.0-py3-none-any.whl.metadata (7.1 kB)
Collecting anyio<5,>=4.10.0 (from openai==3.69.1->-r requirements.txt (line 1))
  Downloading anyio-4.16.0-py3-none-any.whl.metadata (4.7 kB)
Collecting httpx2<3,>=2.12.0 (from openai==3.69.1->-r requirements.txt (line 1))
  Downloading httpx2-2.18.1-py3-none-any.whl.metadata (9.7 kB)
Collecting jiter<1,>=0.16.0 (from openai==3.69.1->-r requirements.txt (line 1))
  Downloading jiter-0.19.0-cp311-cp311-macosx_10_12_x86_64.whl.metadata (5.2 kB)
Collecting sniffio (from openai==3.69.1->-r requirements.txt (line 1))
  Downloading sniffio-1.3.1-py3-none-any.whl.metadata (3.9 kB)
Collecting typing-extensions<5,>=4.14 (from openai==3.69.1->-r requirements.txt (line 1))
  Downloading typing_extensions-4.16.0-py3-none-any.whl.metadata (3.3 kB)
Collecting annotated-types>=0.6.0 (from pydantic==2.14.4->-r requirements.txt (line 6))
  Downloading annotated_types-0.8.0-py3-none-any.whl.metadata (15 kB)
Collecting pydantic-core==2.50.5 (from pydantic==2.14.4->-r requirements.txt (line 6))
  Downloading pydantic_core-2.50.5-cp311-cp311-macosx_10_12_x86_64.whl.metadata (6.6 kB)
Collecting typing-inspection>=0.4.4 (from pydantic==2.14.4->-r requirements.txt (line 6))
  Downloading typing_inspection-0.4.5-py3-none-any.whl.metadata (2.6 kB)
Collecting starlette>=1.6.0 (from fastapi==0.168.1->-r requirements.txt (line 3))
  Downloading starlette-1.10.0-py3-none-any.whl.metadata (6.6 kB)
Collecting annotated-doc>=0.0.2 (from fastapi==0.168.1->-r requirements.txt (line 3))
  Downloading annotated_doc-0.0.7-py3-none-any.whl.metadata (6.4 kB)
Collecting opentelemetry-api>=1.44.0 (from fastapi==0.168.1->-r requirements.txt (line 3))
  Downloading opentelemetry_api-1.46.1-py3-none-any.whl.metadata (1.5 kB)
Collecting click>=7.0 (from uvicorn==0.57.0->-r requirements.txt (line 4))
  Downloading click-8.5.1-py3-none-any.whl.metadata (2.6 kB)
Collecting h11>=0.8 (from uvicorn==0.57.0->-r requirements.txt (line 4))
  Downloading h11-0.16.0-py3-none-any.whl.metadata (8.3 kB)
Collecting charset_normalizer<4,>=2 (from requests==2.34.2->-r requirements.txt (line 5))
  Downloading charset_normalizer-3.5.3-cp311-cp311-macosx_10_9_universal2.whl.metadata (43 kB)
Collecting idna<4,>=2.5 (from requests==2.34.2->-r requirements.txt (line 5))
  Downloading idna-3.22-py3-none-any.whl.metadata (7.2 kB)
Collecting urllib3<3,>=1.26 (from requests==2.34.2->-r requirements.txt (line 5))
  Downloading urllib3-2.8.1-py3-none-any.whl.metadata (6.9 kB)
Collecting certifi>=2023.5.7 (from requests==2.34.2->-r requirements.txt (line 5))
  Downloading certifi-2026.11.20-py3-none-any.whl.metadata (2.5 kB)
Collecting iniconfig>=2 (from pytest==9.2.0->-r requirements.txt (line 7))
  Downloading iniconfig-2.3.1-py3-none-any.whl.metadata (2.8 kB)
Collecting packaging>=24 (from pytest==9.2.0->-r requirements.txt (line 7))
  Downloading packaging-26.4-py3-none-any.whl.metadata (3.5 kB)
Collecting pluggy<2,>=1.6 (from pytest==9.2.0->-r requirements.txt (line 7))
  Downloading pluggy-1.7.0-py3-none-any.whl.metadata (5.0 kB)
Collecting pygments>=2.15 (from pytest==9.2.0->-r requirements.txt (line 7))
  Downloading pygments-2.21.0-py3-none-any.whl.metadata (2.5 kB)
Collecting httpcore==1.* (from httpx==0.29.0->-r requirements.txt (line 8))
  Downloading httpcore-1.0.9-py3-none-any.whl.metadata (21 kB)
Collecting httpcore2==2.18.1 (from httpx2<3,>=2.12.0->openai==3.69.1->-r requirements.txt (line 1))
  Downloading httpcore2-2.18.1-py3-none-any.whl.metadata (31 kB)
Collecting truststore>=0.10 (from httpx2<3,>=2.12.0->openai==3.69.1->-r requirements.txt (line 1))
  Downloading truststore-0.10.5-py3-none-any.whl.metadata (4.5 kB)
Downloading openai-3.69.1-py3-none-any.whl (2.7 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 2.7/2.7 MB 13.2 MB/s  0:00:00
Downloading pydantic-2.14.4-py3-none-any.whl (494 kB)
Downloading python_dotenv-1.2.4-py3-none-any.whl (23 kB)
Downloading fastapi-0.168.1-py3-none-any.whl (164 kB)
Downloading uvicorn-0.57.0-py3-none-any.whl (89 kB)
Downloading requests-2.34.2-py3-none-any.whl (73 kB)
Downloading pytest-9.2.0-py3-none-any.whl (411 kB)
Downloading httpx-0.29.0-py3-none-any.whl (73 kB)
Downloading pydantic_core-2.50.5-cp311-cp311-macosx_10_12_x86_64.whl (2.2 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 2.2/2.2 MB 13.2 MB/s  0:00:00
Downloading anyio-4.16.0-py3-none-any.whl (134 kB)
Downloading charset_normalizer-3.5.3-cp311-cp311-macosx_10_9_universal2.whl (409 kB)
Downloading httpcore-1.0.9-py3-none-any.whl (78 kB)
Downloading httpx2-2.18.1-py3-none-any.whl (99 kB)
Downloading httpcore2-2.18.1-py3-none-any.whl (87 kB)
Downloading idna-3.22-py3-none-any.whl (70 kB)
Downloading jiter-0.19.0-cp311-cp311-macosx_10_12_x86_64.whl (289 kB)
Downloading pluggy-1.7.0-py3-none-any.whl (27 kB)
Downloading typing_extensions-4.16.0-py3-none-any.whl (45 kB)
Downloading urllib3-2.8.1-py3-none-any.whl (137 kB)
Downloading annotated_doc-0.0.7-py3-none-any.whl (5.3 kB)
Downloading annotated_types-0.8.0-py3-none-any.whl (13 kB)
Downloading certifi-2026.11.20-py3-none-any.whl (127 kB)
Downloading click-8.5.1-py3-none-any.whl (126 kB)
Downloading h11-0.16.0-py3-none-any.whl (37 kB)
Downloading iniconfig-2.3.1-py3-none-any.whl (7.6 kB)
Downloading opentelemetry_api-1.46.1-py3-none-any.whl (65 kB)
Downloading packaging-26.4-py3-none-any.whl (140 kB)
Downloading pygments-2.21.0-py3-none-any.whl (1.3 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 1.3/1.3 MB 13.3 MB/s  0:00:00
Downloading starlette-1.10.0-py3-none-any.whl (80 kB)
Downloading truststore-0.10.5-py3-none-any.whl (19 kB)
Downloading typing_inspection-0.4.5-py3-none-any.whl (14 kB)
Downloading sniffio-1.3.1-py3-none-any.whl (10 kB)
Installing collected packages: urllib3, typing-extensions, truststore, sniffio, python-dotenv, pygments, pluggy, packaging, jiter, iniconfig, idna, h11, click, charset_normalizer, certifi, annotated-types, annotated-doc, uvicorn, typing-inspection, requests, pytest, pydantic-core, opentelemetry-api, httpcore2, httpcore, anyio, starlette, pydantic, httpx2, httpx, openai, fastapi

Successfully installed annotated-doc-0.0.7 annotated-types-0.8.0 anyio-4.16.0 certifi-2026.11.20 charset_normalizer-3.5.3 click-8.5.1 fastapi-0.168.1 h11-0.16.0 httpcore-1.0.9 httpcore2-2.18.1 httpx-0.29.0 httpx2-2.18.1 idna-3.22 iniconfig-2.3.1 jiter-0.19.0 openai-3.69.1 opentelemetry-api-1.46.1 packaging-26.4 pluggy-1.7.0 pydantic-2.14.4 pydantic-core-2.50.5 pygments-2.21.0 pytest-9.2.0 python-dotenv-1.2.4 requests-2.34.2 sniffio-1.3.1 starlette-1.10.0 truststore-0.10.5 typing-extensions-4.16.0 typing-inspection-0.4.5 urllib3-2.8.1 uvicorn-0.57.0
```

## Offline pytest transcript

```text
============================= test session starts ==============================
platform darwin -- Python 3.11.13, pytest-9.2.0, pluggy-1.7.0 -- <conda-prefix>/envs/hospital-feedback-verify/bin/python
cachedir: .pytest_cache
rootdir: <verification-workspace>
plugins: anyio-4.16.0
collecting ... collected 151 items

tests/test_destination.py::test_creation_and_duplicate PASSED            [  0%]
tests/test_destination.py::test_auth PASSED                              [  1%]
tests/test_destination.py::test_invalid[topic-invalid] PASSED            [  1%]
tests/test_destination.py::test_invalid[sentiment-value1] PASSED         [  2%]
tests/test_destination.py::test_invalid[summary- ] PASSED                [  3%]
tests/test_destination.py::test_invalid[feedback_comment-] PASSED        [  3%]
tests/test_destination.py::test_invalid[transformation_method-other] PASSED [  4%]
tests/test_destination.py::test_invalid[satisfaction_ratings-value5] PASSED [  5%]
tests/test_destination.py::test_invalid[extra-True] PASSED               [  5%]
tests/test_destination.py::test_changed_rating PASSED                    [  6%]
tests/test_destination.py::test_fallback_fixture PASSED                  [  7%]
tests/test_destination.py::test_retry[2] PASSED                          [  7%]
tests/test_destination.py::test_retry[3] PASSED                          [  8%]
tests/test_destination.py::test_lost_confirmation PASSED                 [  9%]
tests/test_destination.py::test_bad_receipt[{] PASSED                    [  9%]
tests/test_destination.py::test_bad_receipt[{}] PASSED                   [ 10%]
tests/test_destination.py::test_bad_receipt[{"status":"created","source_id":"wrong"}] PASSED [ 11%]
tests/test_destination.py::test_bad_receipt[{"status":"duplicate","source_id":"FB-001"}] PASSED [ 11%]
tests/test_destination.py::test_missing_config[DESTINATION_API_KEY] PASSED [ 12%]
tests/test_destination.py::test_missing_config[DESTINATION_API_URL] PASSED [ 13%]
tests/test_destination.py::test_destination_resilience[sequence0] PASSED [ 13%]
tests/test_destination.py::test_destination_resilience[sequence1] PASSED [ 14%]
tests/test_destination.py::test_destination_resilience[sequence2] PASSED [ 15%]
tests/test_destination.py::test_destination_resilience[sequence3] PASSED [ 15%]
tests/test_destination.py::test_destination_resilience[sequence4] PASSED [ 16%]
tests/test_destination.py::test_destination_resilience[sequence5] PASSED [ 17%]
tests/test_destination.py::test_destination_resilience[sequence6] PASSED [ 17%]
tests/test_destination.py::test_destination_resilience[sequence7] PASSED [ 18%]
tests/test_destination.py::test_unverified_receipts[201-body0] PASSED    [ 19%]
tests/test_destination.py::test_unverified_receipts[200-body1] PASSED    [ 19%]
tests/test_destination.py::test_unverified_receipts[409-body2] PASSED    [ 20%]
tests/test_destination.py::test_unverified_receipts[409-body3] PASSED    [ 21%]
tests/test_input_validation.py::test_valid_file PASSED                   [ 21%]
tests/test_input_validation.py::test_invalid_file PASSED                 [ 22%]
tests/test_input_validation.py::test_preservation[True-] PASSED          [ 23%]
tests/test_input_validation.py::test_preservation[True- \t ] PASSED      [ 23%]
tests/test_input_validation.py::test_preservation[True-  Tr\xe8s bien  ] PASSED [ 24%]
tests/test_input_validation.py::test_preservation[False-] PASSED         [ 25%]
tests/test_input_validation.py::test_preservation[False- \t ] PASSED     [ 25%]
tests/test_input_validation.py::test_preservation[False-  Tr\xe8s bien  ] PASSED [ 26%]
tests/test_input_validation.py::test_required[source_id] PASSED          [ 27%]
tests/test_input_validation.py::test_required[respondent_type] PASSED    [ 27%]
tests/test_input_validation.py::test_required[submission_date] PASSED    [ 28%]
tests/test_input_validation.py::test_required[satisfaction_ratings] PASSED [ 29%]
tests/test_input_validation.py::test_required[feedback_comment] PASSED   [ 29%]
tests/test_input_validation.py::test_invalid_fields[source_id-values0] PASSED [ 30%]
tests/test_input_validation.py::test_invalid_fields[department-values1] PASSED [ 31%]
tests/test_input_validation.py::test_invalid_fields[submission_date-values2] PASSED [ 31%]
tests/test_input_validation.py::test_invalid_fields[respondent_type-values3] PASSED [ 32%]
tests/test_input_validation.py::test_invalid_fields[feedback_context-values4] PASSED [ 33%]
tests/test_input_validation.py::test_invalid_fields[feedback_comment-values5] PASSED [ 33%]
tests/test_input_validation.py::test_invalid_fields[satisfaction_ratings-values6] PASSED [ 34%]
tests/test_input_validation.py::test_rating[0] PASSED                    [ 35%]
tests/test_input_validation.py::test_rating[6] PASSED                    [ 35%]
tests/test_input_validation.py::test_rating[True] PASSED                 [ 36%]
tests/test_input_validation.py::test_rating[False] PASSED                [ 37%]
tests/test_input_validation.py::test_rating[4.0] PASSED                  [ 37%]
tests/test_input_validation.py::test_rating[4] PASSED                    [ 38%]
tests/test_input_validation.py::test_rating[None] PASSED                 [ 39%]
tests/test_input_validation.py::test_rating[excellent] PASSED            [ 39%]
tests/test_input_validation.py::test_missing_categories PASSED           [ 40%]
tests/test_input_validation.py::test_extra[True] PASSED                  [ 41%]
tests/test_input_validation.py::test_extra[False] PASSED                 [ 41%]
tests/test_input_validation.py::test_bad_file[-Invalid JSON] PASSED      [ 42%]
tests/test_input_validation.py::test_bad_file[{-Invalid JSON] PASSED     [ 43%]
tests/test_input_validation.py::test_bad_file[\xff-UTF-8] PASSED         [ 43%]
tests/test_input_validation.py::test_bad_file[[]-one JSON object] PASSED [ 44%]
tests/test_input_validation.py::test_bad_file[null-one JSON object] PASSED [ 45%]
tests/test_input_validation.py::test_bad_file[{"a":1,"a":2}-Duplicate] PASSED [ 45%]
tests/test_input_validation.py::test_file_errors PASSED                  [ 46%]
tests/test_integration.py::test_cli_and_persistent_duplicate PASSED      [ 47%]
tests/test_integration.py::test_invalid_input PASSED                     [ 47%]
tests/test_integration.py::test_actual_fallback[] PASSED                 [ 48%]
tests/test_integration.py::test_actual_fallback[ \t ] PASSED             [ 49%]
tests/test_integration.py::test_transformation_rejected[missing] PASSED  [ 49%]
tests/test_integration.py::test_transformation_rejected[extra] PASSED    [ 50%]
tests/test_integration.py::test_transformation_rejected[category] PASSED [ 50%]
tests/test_integration.py::test_transformation_rejected[provider] PASSED [ 51%]
tests/test_integration.py::test_resume_and_changed_input PASSED          [ 52%]
tests/test_integration.py::test_duplicate_at_destination PASSED          [ 52%]
tests/test_integration.py::test_corrupt_history_blocks_model PASSED      [ 53%]
tests/test_integration.py::test_comment_only_through_coordinator PASSED  [ 54%]
tests/test_integration.py::test_no_model_if_destination_unconfigured PASSED [ 54%]
tests/test_integration.py::test_mandatory_failure[missing_input_field-INPUT_VALIDATION_FAILED-counts0] PASSED [ 55%]
tests/test_integration.py::test_mandatory_failure[invalid_input_type-INPUT_VALIDATION_FAILED-counts1] PASSED [ 56%]
tests/test_integration.py::test_mandatory_failure[invalid_llm_json-LLM_INVALID_JSON-counts2] PASSED [ 56%]
tests/test_integration.py::test_mandatory_failure[missing_llm_field-LLM_SCHEMA_INVALID-counts3] PASSED [ 57%]
tests/test_integration.py::test_mandatory_failure[destination_failure-DESTINATION_RETRY_EXHAUSTED-counts4] PASSED [ 58%]
tests/test_integration.py::test_mandatory_failure[duplicate_source-DUPLICATE_SOURCE-counts5] PASSED [ 58%]
tests/test_integration.py::test_review_once_even_on_recovery[positive] PASSED [ 59%]
tests/test_integration.py::test_review_once_even_on_recovery[negative] PASSED [ 60%]
tests/test_integration.py::test_review_once_even_on_recovery[neutral] PASSED [ 60%]
tests/test_integration.py::test_review_once_even_on_recovery[mixed] PASSED [ 61%]
tests/test_integration.py::test_review_once_even_on_recovery[unknown] PASSED [ 62%]
tests/test_integration.py::test_no_review_for_other_or_invalid[normal] PASSED [ 62%]
tests/test_integration.py::test_no_review_for_other_or_invalid[fallback] PASSED [ 63%]
tests/test_integration.py::test_no_review_for_other_or_invalid[invalid] PASSED [ 64%]
tests/test_integration.py::test_history_integrity[receipt_id] PASSED     [ 64%]
tests/test_integration.py::test_history_integrity[status] PASSED         [ 65%]
tests/test_integration.py::test_history_integrity[missing] PASSED        [ 66%]
tests/test_integration.py::test_history_integrity[code] PASSED           [ 66%]
tests/test_integration.py::test_history_integrity[record] PASSED         [ 67%]
tests/test_integration.py::test_history_integrity[partial] PASSED        [ 68%]
tests/test_integration.py::test_export_repair_without_redelivery PASSED  [ 68%]
tests/test_integration.py::test_no_repair_from_conflict PASSED           [ 69%]
tests/test_integration.py::test_lock_unavailable[True] PASSED            [ 70%]
tests/test_integration.py::test_lock_unavailable[False] PASSED           [ 70%]
tests/test_integration.py::test_concurrent_processes PASSED              [ 71%]
tests/test_integration.py::test_unvalidated_input_redaction PASSED       [ 72%]
tests/test_integration.py::test_provider_error_body_excluded_from_audit PASSED [ 72%]
tests/test_integration.py::test_cli_sanitizes_provider_failure PASSED    [ 73%]
tests/test_integration.py::test_interrupted_after_post_does_not_claim_success PASSED [ 74%]
tests/test_integration.py::test_unverified_conflict_is_never_success PASSED [ 74%]
tests/test_llm_transform.py::test_prompt PASSED                          [ 75%]
tests/test_llm_transform.py::test_one_request[None-fixture0] PASSED      [ 76%]
tests/test_llm_transform.py::test_one_request[No comment.-fixture1] PASSED [ 76%]
tests/test_llm_transform.py::test_one_request[  Tr\xe8s bien  -fixture2] PASSED [ 77%]
tests/test_llm_transform.py::test_fallback_without_credentials[] PASSED  [ 78%]
tests/test_llm_transform.py::test_fallback_without_credentials[ \t ] PASSED [ 78%]
tests/test_llm_transform.py::test_invalid_source PASSED                  [ 79%]
tests/test_llm_transform.py::test_missing_key PASSED                     [ 80%]
tests/test_llm_transform.py::test_reject_model_content[{] PASSED         [ 80%]
tests/test_llm_transform.py::test_reject_model_content[[]] PASSED        [ 81%]
tests/test_llm_transform.py::test_reject_model_content[null] PASSED      [ 82%]
tests/test_llm_transform.py::test_reject_model_content[None] PASSED      [ 82%]
tests/test_llm_transform.py::test_reject_model_content[{}] PASSED        [ 83%]
tests/test_llm_transform.py::test_reject_model_content[~~~] PASSED       [ 84%]
tests/test_llm_transform.py::test_reject_model_content[content6] PASSED  [ 84%]
tests/test_llm_transform.py::test_reject_model_content[content7] PASSED  [ 85%]
tests/test_llm_transform.py::test_reject_model_content[content8] PASSED  [ 86%]
tests/test_llm_transform.py::test_reject_model_content[content9] PASSED  [ 86%]
tests/test_llm_transform.py::test_reject_model_content[{"topic": "waiting_time", "sentiment": "mixed"}] PASSED [ 87%]
tests/test_llm_transform.py::test_reject_model_content[content11] PASSED [ 88%]
tests/test_llm_transform.py::test_reject_model_content[content12] PASSED [ 88%]
tests/test_llm_transform.py::test_reject_model_content[content13] PASSED [ 89%]
tests/test_llm_transform.py::test_reject_model_content[content14] PASSED [ 90%]
tests/test_llm_transform.py::test_reject_model_content[content15] PASSED [ 90%]
tests/test_llm_transform.py::test_reject_model_content[{"topic": "waiting_time", "sentiment": "mixed", "summary": ""}] PASSED [ 91%]
tests/test_llm_transform.py::test_reject_model_content[{"topic": "waiting_time", "sentiment": "mixed", "summary": "  "}] PASSED [ 92%]
tests/test_llm_transform.py::test_reject_model_content[{"topic": "waiting_time", "sentiment": "mixed", "summary": null}] PASSED [ 92%]
tests/test_llm_transform.py::test_reject_model_content[{"topic": "waiting_time", "sentiment": "mixed", "summary": 1}] PASSED [ 93%]
tests/test_llm_transform.py::test_reject_model_content[{"topic": "waiting_time", "sentiment": "mixed", "summary": {}}] PASSED [ 94%]
tests/test_llm_transform.py::test_provider_failure[refusal] PASSED       [ 94%]
tests/test_llm_transform.py::test_provider_failure[length] PASSED        [ 95%]
tests/test_llm_transform.py::test_provider_failure[empty] PASSED         [ 96%]
tests/test_llm_transform.py::test_provider_failure[503] PASSED           [ 96%]
tests/test_llm_transform.py::test_allowed_categories PASSED              [ 97%]
tests/test_llm_transform.py::test_embedded_instructions_are_only_data[source_id] PASSED [ 98%]
tests/test_llm_transform.py::test_embedded_instructions_are_only_data[satisfaction_ratings] PASSED [ 98%]
tests/test_llm_transform.py::test_embedded_instructions_are_only_data[urgent_human_review_required] PASSED [ 99%]
tests/test_llm_transform.py::test_raw_content_and_provider_secrets_redacted PASSED [100%]

============================= 151 passed in 10.54s =============================
```

This verifies the committed project in one clean macOS environment. It does not verify Linux or live model and destination availability. The checkout and report are under temporary storage and may be removed by operating system cleanup. Live demonstration, presentation and submission remain pending.
