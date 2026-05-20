# Codex Audit: Minimal FunSearch-Style Baseline

Date: 2026-05-20

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

Goal: build a minimal running FunSearch-style baseline for exploring how LLMs discover improved program behavior, using a local LLM served through vLLM/OpenAI-compatible HTTP APIs.

## 1. Main Runnable Entrypoints

### Intended runnable scripts

- `funsearch_bin_packing_local_llm.py`
  - Advertised by `README.md` as the local LLM route.
  - Uses `LocalLLM`, which POSTs to a custom local server at `http://127.0.0.1:11011/completions`.
  - Runs OR3 bin packing with `samples_per_prompt=4`, `evaluate_timeout_seconds=30`, and `global_max_sample_num=10`.

- `funsearch_bin_packing_llm_api.py`
  - Advertised by `README.md` as the external API route.
  - Uses `LLMAPI`, hard-coded to `api.chatanywhere.com.cn` and a placeholder bearer key.
  - Also runs OR3 bin packing with `samples_per_prompt=4`, `evaluate_timeout_seconds=30`, and `global_max_sample_num=10`.

- `llm-server/llm_server.py`
  - Custom Flask/Transformers local inference server.
  - Not OpenAI-compatible. It exposes only `/completions` and returns `{"content": [text, ...]}`.
  - This should not be the target for vLLM integration; vLLM already exposes OpenAI-compatible routes.

- `bin_packing/bin_packing_funsearch.ipynb`
  - Demo notebook. README says not to run it locally because the notebook backend does not support multiprocess running.

### Easiest task/benchmark

The only concrete benchmark in the repository is online bin packing using `bin_packing_utils.datasets['OR3']`.

OR3 is the easiest existing benchmark because:

- The task specification is already embedded in both top-level scripts.
- Dataset data is included directly in `bin_packing_utils.py`.
- The evaluator/sandbox classes in both top-level scripts are explicitly designed for bin packing.

For quick iteration, use a tiny slice of OR3 or a synthetic one-instance dataset before running full OR3.

### Closest baseline command

The closest advertised baseline command is:

```bash
python funsearch_bin_packing_local_llm.py
```

After dependency fixes and vLLM adapter work, the likely baseline should become something like:

```bash
FUNSEARCH_LLM_BASE_URL=http://localhost:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=<model-name> \
FUNSEARCH_LLM_MODE=chat \
python funsearch_bin_packing_local_llm.py
```

or preferably a new tiny/demo command with smaller inputs and sample counts.

## 2. Core Architecture Map

### Prompt construction

- `implementation/programs_database.py`
  - `ProgramsDatabase.get_prompt()` selects a random island and delegates to `Island.get_prompt()`.
  - `Island.get_prompt()` samples previous implementations from clusters, sorts them by score, and calls `_generate_prompt()`.
  - `Island._generate_prompt()` renames previous functions to `priority_v0`, `priority_v1`, etc., then appends a header for the next version with an empty body.

The prompt ends with a function header whose body should be completed by the LLM.

### Sampler / LLM call

- Abstract interface: `implementation/sampler.py`
  - `class LLM`
  - `draw_samples(prompt: str) -> Collection[str]`

- Current local implementation: `funsearch_bin_packing_local_llm.py`
  - `class LocalLLM(sampler.LLM)`
  - POSTs to `http://127.0.0.1:11011/completions`
  - Expects response JSON key `content`, usually a list of generated strings.

- Current external API implementation: `funsearch_bin_packing_llm_api.py`
  - `class LLMAPI(sampler.LLM)`
  - Calls `/v1/chat/completions` through `http.client.HTTPSConnection`.
  - Host, model, and API key are hard-coded.

### Candidate parsing / trimming

There are two trimming stages:

- Top-level script helper `_trim_preface_of_body(sample: str)`
  - Removes text before the first line beginning exactly with `def`.
  - Removes the generated `def ...:` line and returns only the function body.
  - This is brittle because it only matches `line[:3] == 'def'`, not indented code fences or leading spaces.

- `implementation/evaluator.py`
  - `_trim_function_body(generated_code: str)` wraps the candidate in `def fake_function_header():\n...`, parses it with `ast.parse`, and repeatedly trims invalid trailing lines until parse succeeds.
  - `_sample_to_program(...)` replaces the template function body with the trimmed candidate body and renames ancestor calls if needed.

### Evaluator / sandbox

- `implementation/evaluator.py`
  - `Evaluator.analyse()` converts an LLM sample into a full program, then runs the sandbox once per input key.
  - Successful scores are registered in the database.

- Concrete sandbox lives in both top-level scripts:
  - `funsearch_bin_packing_local_llm.py::Sandbox`
  - `funsearch_bin_packing_llm_api.py::Sandbox`

These sandbox classes:

- Create a `multiprocessing.Process`.
- Execute the full program with `exec(program, all_globals_namespace)`.
- Call the decorated run function, usually `evaluate(dataset)`.
- Return `(score, True)` if the result is an `int` or `float`, otherwise `(None, False)`.

### Score calculation

- The bin-packing `evaluate()` function embedded in the top-level scripts returns `-np.mean(num_bins)`.
- Fewer bins means a less negative score, so higher is better.
- `implementation/programs_database.py::_reduce_score()` averages per-test scores across input keys.

### Database / population / island logic

- `implementation/programs_database.py`
  - `ProgramsDatabase` owns a list of `Island` objects.
  - Each `Island` clusters programs by score signature.
  - Cluster sampling uses softmax over cluster scores.
  - Within a cluster, shorter programs are sampled with higher probability.
  - Weak islands reset after `reset_period`.

### Stopping condition

- `implementation/sampler.py::Sampler.sample()`
  - Infinite loop unless `max_sample_nums` is set.
  - Stops when class variable `_global_samples_nums >= max_sample_nums`.

Current top-level scripts set:

```python
global_max_sample_num = 10
```

Important issue: broad `except: continue` blocks in `Sampler.sample()` and LLM classes can turn real errors into silent infinite loops.

### Logging / output saving

- `implementation/profile.py::Profiler`
  - Writes TensorBoard scalars.
  - Writes one JSON file per evaluated function under `<log_dir>/samples/samples_<sample_order>.json`.
  - JSON currently includes only:
    - `sample_order`
    - `function`
    - `score`

- Console output includes evaluated function, score, sample time, evaluate time, and sample order.

It does not currently log raw LLM output, prompts, parsed body, parent/version metadata, error reasons, per-test scores, or full run config.

## 3. Current Run Status

### Python version

```bash
python --version
python3 --version
```

Output:

```text
Python 3.10.0
Python 3.10.0
```

### Dependency smoke test

Command:

```bash
python - <<'PY'
mods = ['numpy','scipy','numba','torch','tensorboard','tensorboardX','requests','flask','transformers','bitsandbytes','absl']
for m in mods:
    try:
        mod = __import__(m)
        print(f'{m}: OK {getattr(mod, "__version__", "")}'.rstrip())
    except Exception as e:
        print(f'{m}: FAIL {type(e).__name__}: {e}')
PY
```

Important output:

```text
numpy: OK 2.2.4
scipy: FAIL ModuleNotFoundError: No module named 'scipy'
numba: FAIL ModuleNotFoundError: No module named 'numba'
torch: OK 2.2.2
tensorboard: FAIL ModuleNotFoundError: No module named 'tensorboard'
tensorboardX: FAIL ModuleNotFoundError: No module named 'tensorboardX'
requests: OK 2.32.3
flask: OK 3.1.3
transformers: FAIL ModuleNotFoundError: No module named 'transformers'
bitsandbytes: FAIL ModuleNotFoundError: No module named 'bitsandbytes'
absl: FAIL ModuleNotFoundError: No module named 'absl'
```

Torch also emitted a warning that it was compiled against NumPy 1.x while the environment has NumPy 2.2.4. That may matter if TensorBoard logging continues importing through `torch.utils.tensorboard`.

### Advertised local command

Command:

```bash
python funsearch_bin_packing_local_llm.py
```

Result: fails before algorithm startup.

Error:

```text
ModuleNotFoundError: No module named 'absl'
```

The failure occurs while importing `implementation/code_manipulation.py`, before the LLM server or evaluator is reached.

### Completion status

The advertised baseline does not complete in the current environment.

It does not currently produce a score or candidate program in a normal run.

### Shimmed architecture probe

I also ran a read-only probe with in-memory shims for missing dependencies plus a dummy LLM and `numba_accelerate=False`. This was not a real repository run, but it confirmed the internal pipeline can score candidates once imports and multiprocessing are satisfied.

The dummy run:

- Evaluated the initial bin-packing priority on a tiny synthetic dataset.
- Produced score `-3.0`.
- Evaluated a dummy candidate body `return -bins`.
- Produced score `-2.0`.

This suggests the core FunSearch loop is close to runnable after dependency cleanup, error visibility, and LLM adapter work.

## 4. Local vLLM Integration Assessment

### Current LLM abstraction to modify

The correct abstraction point is:

- `implementation/sampler.py::LLM`

The minimal implementation can be a new subclass, probably in a new file or near the current entrypoint:

- `OpenAICompatibleLLM(sampler.LLM)`

Better long-term placement:

- `implementation/llm.py` or `implementation/openai_sampler.py`

Minimal-change placement:

- Add a new class in `funsearch_bin_packing_local_llm.py` and wire `ClassConfig(llm_class=OpenAICompatibleLLM, sandbox_class=Sandbox)`.

### Completions, chat messages, or raw function bodies?

The algorithm internally expects the LLM to receive a source-code prompt and return raw Python code for the body of the next function.

Current routes:

- Custom local server receives a plain `prompt` string and returns raw completions.
- External API route sends one chat message with the prompt plus an instruction suffix.

For vLLM, both `/v1/completions` and `/v1/chat/completions` can work. The adapter should support `FUNSEARCH_LLM_MODE=chat` or `FUNSEARCH_LLM_MODE=completions`.

### Exact output format the evaluator expects

The evaluator expects each sample passed to `Evaluator.analyse()` to be an indented Python function body for the function under evolution.

For bin packing, valid output should be equivalent to:

```python
    priorities = -bins
    return priorities
```

The generated body is inserted into:

```python
def priority(item: float, bins: np.ndarray) -> np.ndarray:
    <candidate body here>
```

The candidate function must return a NumPy-compatible array of priorities with the same shape as `bins`. It may use names available in the program preface, currently `np`.

The adapter may accept model responses that include:

- A full `def priority_vN(...):` function, if `_trim_preface_of_body()` strips it.
- Markdown fences or explanatory prose only if trimming is improved.

For reliability, the prompt should ask for only the indented function body, no markdown, no explanations.

### Where environment variables should be read

Read these in the LLM adapter constructor:

- `FUNSEARCH_LLM_BASE_URL`
- `FUNSEARCH_LLM_API_KEY`
- `FUNSEARCH_LLM_MODEL`
- `FUNSEARCH_LLM_MODE`

This keeps configuration near the LLM client and avoids contaminating the core algorithm.

Additional optional env vars worth adding:

- `FUNSEARCH_LLM_TEMPERATURE`
- `FUNSEARCH_LLM_MAX_TOKENS`
- `FUNSEARCH_SAMPLES_PER_PROMPT`
- `FUNSEARCH_MAX_SAMPLES`
- `FUNSEARCH_EVAL_TIMEOUT_SECONDS`
- `FUNSEARCH_LOG_DIR`

### Minimal OpenAI-compatible adapter

Use `requests`, already installed.

Pseudo-shape:

```python
class OpenAICompatibleLLM(sampler.LLM):
    def __init__(self, samples_per_prompt: int, trim: bool = True):
        super().__init__(samples_per_prompt)
        self.base_url = os.environ.get("FUNSEARCH_LLM_BASE_URL", "http://localhost:8000/v1").rstrip("/")
        self.api_key = os.environ.get("FUNSEARCH_LLM_API_KEY", "local-token")
        self.model = os.environ["FUNSEARCH_LLM_MODEL"]
        self.mode = os.environ.get("FUNSEARCH_LLM_MODE", "chat")

    def draw_samples(self, prompt: str) -> Collection[str]:
        return [self._draw_sample(prompt) for _ in range(self._samples_per_prompt)]
```

For chat mode, POST:

```text
{base_url}/chat/completions
```

with:

```json
{
  "model": "...",
  "messages": [{"role": "user", "content": "<prompt plus output instructions>"}],
  "temperature": 0.7,
  "max_tokens": 512
}
```

Read:

```python
data["choices"][0]["message"]["content"]
```

For completions mode, POST:

```text
{base_url}/completions
```

with:

```json
{
  "model": "...",
  "prompt": "<prompt plus output instructions>",
  "temperature": 0.7,
  "max_tokens": 512
}
```

Read:

```python
data["choices"][0]["text"]
```

Must add request timeout and raise/log non-200 responses instead of retrying forever.

## 5. Evaluation Safety and Reliability

### Subprocess execution

Yes. The concrete bin-packing sandbox uses `multiprocessing.Process`.

Location:

- `funsearch_bin_packing_local_llm.py::Sandbox.run`
- `funsearch_bin_packing_llm_api.py::Sandbox.run`

### Timeouts

Yes. `process.join(timeout=timeout_seconds)` is used. If still alive, the process is terminated.

Current default from `config.Config` is `evaluate_timeout_seconds=30`.

### Exceptions

Exceptions inside `_compile_and_run_function()` are caught and converted to `(None, False)`.

Problem: exception details are discarded. This makes debugging model failures unnecessarily hard.

### Can generated code hang the run?

A generated infinite loop inside the evaluated process should be killed after timeout.

However:

- The sampler itself can hang forever because broad `except: continue` hides errors.
- The current LLM request code can retry forever with no timeout.
- If initial evaluation fails and no program is registered, `Sampler.sample()` can repeatedly fail while trying to sample prompts from empty islands.

### File/network/import access

Generated code is executed with:

```python
exec(program, all_globals_namespace)
```

No restricted builtins are provided. Generated code can probably:

- import modules
- access files
- access network
- allocate memory
- spawn subprocesses

The process timeout helps with hangs but does not provide a security sandbox.

### Acceptability

This is acceptable only for trusted local experiments where generated code is considered untrusted for reliability but not for security. It is not acceptable for adversarial code or shared/multi-user environments.

Minimum acceptable improvement for this project:

- Keep subprocess timeout.
- Disable `numba_accelerate` by default for the first baseline, because `numba` is missing and model-generated NumPy often breaks nopython mode.
- Capture exception text and timeout reason.
- Optionally pass restricted globals with a small allowlist, but do not spend too much of the 5-prompt budget on a hardened sandbox.

## 6. Observability Assessment

### Currently logs raw LLM output?

No. The custom local LLM server prints response content, but the FunSearch run does not persist raw LLM output.

### Parsed candidate code?

Partially. `Profiler` writes the final `Function` string after parsing/trimming and template insertion.

### Generation/sample number?

Yes, `global_sample_nums` is stored and emitted as `sample_order`.

Initial seed program uses sample order `0`.

### Parent program?

No. Prompt island and version metadata are passed through `Evaluator.analyse()`, but not persisted.

### Score?

Yes, reduced score is persisted. Per-test scores are not.

### Errors?

No. Failed programs get `score: null`, but error reasons are not captured.

### Best-so-far program?

Partially. TensorBoard tracks best score, and console updates current best internally, but no explicit `best_so_far.py` or structured best record is written.

### Run configuration?

No structured run config is written.

### Minimum logging changes

Add JSONL logging for each sample, preferably `logs/<run>/samples.jsonl`, with:

- `sample_order`
- `timestamp`
- `island_id`
- `version_generated`
- `prompt`
- `raw_llm_output`
- `parsed_body`
- `function`
- `score`
- `scores_per_test`
- `runs_ok`
- `error`
- `sample_time`
- `evaluate_time`
- `is_best`

Also write:

- `logs/<run>/config.json`
- `logs/<run>/best_program.py`
- `logs/<run>/best_sample.json`

This is the minimum needed to study how behavior was discovered.

## 7. Easy vs Hard Parts

### Easy changes likely doable in one Codex prompt each

- Add/install a reproducible dependency path or trim requirements to the minimal baseline: `numpy`, `scipy`, `absl-py`, `requests`; make `torch`, `transformers`, `bitsandbytes`, `tensorboard`, and `numba` optional for vLLM baseline.
- Add a tiny bin-packing demo input and a deterministic dummy LLM mode.
- Disable numba acceleration by default for the minimal baseline.
- Add an OpenAI-compatible vLLM adapter using `requests`.
- Read vLLM configuration from environment variables.
- Add request timeouts and visible exceptions in LLM calls.
- Replace broad `except: continue` with bounded retries and useful error logging.
- Improve trimming for markdown fences and full-function responses.
- Add structured JSONL sample logging.
- Add `best_program.py` and `config.json` outputs.

### Hard/risky changes that may exceed the 5-prompt budget

- True security sandboxing for arbitrary generated Python, including imports, filesystem, network, memory, process limits, and OS-level isolation.
- Fully general benchmark/task framework beyond bin packing.
- Robust multi-process or distributed sampler/evaluator orchestration.
- High-quality prompt engineering across many local models.
- Numba acceleration for arbitrary generated NumPy code.
- Resumable experiment database with deduplication, restart, and provenance.
- Comprehensive tests for AST trimming, code execution safety, and island evolution.

## 8. Revised 5-Prompt Plan

Prompt 1 is this audit.

### Prompt 2: Get the current demo reproducibly running

Implementation prompt:

> Make the smallest changes needed so a tiny bin-packing FunSearch demo runs end-to-end without an external LLM. Do not add vLLM yet. Add a deterministic dummy LLM mode that returns one or two valid candidate bodies, use a tiny built-in bin-packing dataset, disable numba by default, and make dependency/import failures visible. Keep the full OR3 path available. Update README or add a short command note if needed.

Likely files to edit:

- `funsearch_bin_packing_local_llm.py`
- `implementation/sampler.py`
- `implementation/profile.py`
- Possibly `requirements.txt`

Acceptance criteria:

- A command runs without contacting an LLM.
- It evaluates the seed program and at least one dummy candidate.
- It prints or writes at least one score.
- It terminates without infinite retry loops.

Commands to run:

```bash
python --version
FUNSEARCH_LLM_BACKEND=dummy FUNSEARCH_MAX_SAMPLES=2 python funsearch_bin_packing_local_llm.py
```

Expected output:

- Console output showing evaluated seed function.
- Console output showing at least one candidate function.
- At least one numeric score.
- Clean process exit.

### Prompt 3: Add vLLM/OpenAI-compatible sampler

Implementation prompt:

> Add an OpenAI-compatible LLM adapter for vLLM. It should support `FUNSEARCH_LLM_BASE_URL`, `FUNSEARCH_LLM_API_KEY`, `FUNSEARCH_LLM_MODEL`, and `FUNSEARCH_LLM_MODE=chat|completions`. Use request timeouts, bounded retries, clear error messages, and return raw candidate strings to the existing evaluator. Keep dummy mode for tests. Do not remove the old custom local LLM class unless it gets in the way.

Likely files to edit:

- `funsearch_bin_packing_local_llm.py`
- Possibly new `implementation/openai_llm.py`
- `implementation/sampler.py`

Acceptance criteria:

- Dummy mode still passes.
- vLLM mode constructs the right endpoint and payload for both chat and completions.
- Missing `FUNSEARCH_LLM_MODEL` fails fast with a clear message.
- Non-200 responses are visible and do not loop forever.

Commands to run:

```bash
FUNSEARCH_LLM_BACKEND=dummy FUNSEARCH_MAX_SAMPLES=2 python funsearch_bin_packing_local_llm.py

FUNSEARCH_LLM_BASE_URL=http://localhost:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=<model-name> \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_MAX_SAMPLES=2 \
python funsearch_bin_packing_local_llm.py
```

Expected output:

- Dummy run completes.
- With vLLM running, at least one model sample is evaluated.
- With vLLM not running, error clearly names the failed URL/request.

### Prompt 4: Add safe-ish evaluation and structured logging

Implementation prompt:

> Improve evaluation reliability and observability without attempting a hardened security sandbox. Keep subprocess evaluation and timeout. Capture timeout and exception reasons, propagate them into structured logs, and write JSONL records containing prompt, raw LLM output, parsed body, final function, score, per-test scores, parent/island/version metadata, timings, and errors. Also write run config and best-so-far program files.

Likely files to edit:

- `implementation/evaluator.py`
- `implementation/profile.py`
- `implementation/programs_database.py`
- `implementation/sampler.py`
- `funsearch_bin_packing_local_llm.py`

Acceptance criteria:

- Failed candidates produce structured error records.
- Successful candidates include score and per-test score details.
- Logs include raw model output and parsed candidate body.
- Best program is saved as a readable `.py` file.

Commands to run:

```bash
rm -rf logs/funsearch_smoke
FUNSEARCH_LLM_BACKEND=dummy FUNSEARCH_LOG_DIR=logs/funsearch_smoke FUNSEARCH_MAX_SAMPLES=3 python funsearch_bin_packing_local_llm.py
find logs/funsearch_smoke -maxdepth 2 -type f -print
python -m json.tool logs/funsearch_smoke/config.json
tail -n 3 logs/funsearch_smoke/samples.jsonl
```

Expected output:

- `logs/funsearch_smoke/config.json`
- `logs/funsearch_smoke/samples.jsonl`
- `logs/funsearch_smoke/best_program.py`
- JSONL records include enough provenance to reconstruct discovery steps.

### Prompt 5: Add tiny experiment mode and analysis report

Implementation prompt:

> Add a tiny experiment mode suitable for local vLLM iteration. It should run a small bin-packing dataset for a small sample budget, save structured logs, and generate a simple markdown analysis report summarizing best score progression, valid/invalid samples, error categories, and best discovered program. Keep the command short and documented.

Likely files to edit:

- `funsearch_bin_packing_local_llm.py`
- Possibly new `analyze_funsearch_run.py`
- `README.md`

Acceptance criteria:

- One command runs a tiny experiment.
- One command generates a markdown report from logs.
- Report includes best score progression, best program, number of successful/failed candidates, and common failure reasons.

Commands to run:

```bash
FUNSEARCH_LLM_BACKEND=dummy FUNSEARCH_EXPERIMENT=tiny FUNSEARCH_MAX_SAMPLES=5 python funsearch_bin_packing_local_llm.py
python analyze_funsearch_run.py logs/funsearch_tiny
```

Expected output:

- Tiny experiment completes quickly.
- Report file, for example `logs/funsearch_tiny/report.md`.
- Report identifies the best sample and includes its code.

## Concise Summary

- Current run status: `python funsearch_bin_packing_local_llm.py` fails during import with `ModuleNotFoundError: No module named 'absl'`; other missing dependencies include `scipy`, `numba`, `tensorboard`, `tensorboardX`, `transformers`, and `bitsandbytes`.
- Easiest benchmark: online bin packing with the embedded OR3 dataset; use a tiny OR3 slice or synthetic one-instance dataset for smoke tests.
- Biggest blocker: environment/dependency cleanup plus broad retry loops that hide failures and can hang forever.
- vLLM integration: straightforward. Add a `sampler.LLM` subclass that calls OpenAI-compatible `/chat/completions` or `/completions` and returns raw candidate code strings.
- Recommended next Codex prompt: Prompt 2, get a deterministic dummy-LLM tiny bin-packing run working end-to-end before adding vLLM.
