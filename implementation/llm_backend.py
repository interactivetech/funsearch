from __future__ import annotations

import ast
import os
import re
import textwrap
from dataclasses import dataclass

import requests


DEFAULT_BASE_URL = 'http://192.168.1.171:8000/v1'
DEFAULT_MODEL = 'Qwen/Qwen3.6-35B-A3B-FP8'
DEFAULT_API_KEY = 'local-token'

STRICT_OUTPUT_INSTRUCTION = '''

Return only the Python function body for the bin-packing priority function.
Do not include markdown, code fences, or explanations.
The code must be indented as a function body.
It must return a NumPy-compatible priorities array shaped like `bins`.
Example valid body:
    priorities = -bins
    return priorities
'''


@dataclass(frozen=True)
class OpenAIBackendConfig:
    base_url: str
    api_key: str
    model: str
    mode: str
    temperature: float
    max_tokens: int
    timeout_seconds: float
    max_retries: int

    @classmethod
    def from_env(cls) -> 'OpenAIBackendConfig':
        mode = os.environ.get('FUNSEARCH_LLM_MODE', 'chat').lower()
        if mode not in {'chat', 'completions'}:
            raise ValueError(
                f'Unsupported FUNSEARCH_LLM_MODE={mode!r}. '
                'Expected "chat" or "completions".'
            )
        return cls(
            base_url=os.environ.get('FUNSEARCH_LLM_BASE_URL', DEFAULT_BASE_URL).rstrip('/'),
            api_key=os.environ.get('FUNSEARCH_LLM_API_KEY', DEFAULT_API_KEY),
            model=os.environ.get('FUNSEARCH_LLM_MODEL', DEFAULT_MODEL),
            mode=mode,
            temperature=float(os.environ.get('FUNSEARCH_LLM_TEMPERATURE', '0.8')),
            max_tokens=int(os.environ.get('FUNSEARCH_LLM_MAX_TOKENS', '512')),
            timeout_seconds=float(os.environ.get('FUNSEARCH_LLM_TIMEOUT_SECONDS', '120')),
            max_retries=int(os.environ.get('FUNSEARCH_LLM_MAX_RETRIES', '2')),
        )

    @property
    def endpoint(self) -> str:
        suffix = 'chat/completions' if self.mode == 'chat' else 'completions'
        return f'{self.base_url}/{suffix}'


class OpenAICompatibleClient:
    def __init__(self, config: OpenAIBackendConfig | None = None) -> None:
        self.config = config or OpenAIBackendConfig.from_env()

    def complete(self, prompt: str) -> str:
        prompt = append_strict_output_instruction(prompt)
        payload = self._payload(prompt)
        last_error: Exception | None = None
        use_auth = bool(self.config.api_key)

        for attempt in range(1, self.config.max_retries + 1):
            try:
                return self._post(payload, use_auth=use_auth)
            except AuthorizationRejectedError as exc:
                last_error = exc
                if use_auth:
                    print(
                        f'Authorization rejected by {self.config.endpoint}; '
                        'retrying once without Authorization header.'
                    )
                    use_auth = False
                    try:
                        return self._post(payload, use_auth=False)
                    except Exception as retry_exc:
                        last_error = retry_exc
                break
            except Exception as exc:
                last_error = exc
                print(
                    f'LLM request failed {attempt}/{self.config.max_retries} '
                    f'for {self.config.endpoint}: {type(exc).__name__}: {exc}'
                )

        raise RuntimeError(
            f'OpenAI-compatible LLM request failed after {self.config.max_retries} '
            f'attempts to {self.config.endpoint}: {last_error}'
        ) from last_error

    def _payload(self, prompt: str) -> dict:
        common = {
            'model': self.config.model,
            'temperature': self.config.temperature,
            'max_tokens': self.config.max_tokens,
        }
        if self.config.mode == 'chat':
            return {
                **common,
                'messages': [{'role': 'user', 'content': prompt}],
            }
        return {
            **common,
            'prompt': prompt,
        }

    def _post(self, payload: dict, use_auth: bool) -> str:
        headers = {'Content-Type': 'application/json'}
        if use_auth:
            headers['Authorization'] = f'Bearer {self.config.api_key}'

        try:
            response = requests.post(
                self.config.endpoint,
                json=payload,
                headers=headers,
                timeout=self.config.timeout_seconds,
            )
        except requests.RequestException as exc:
            raise RuntimeError(f'request to {self.config.endpoint} failed: {exc}') from exc

        if response.status_code in {401, 403} and use_auth:
            raise AuthorizationRejectedError(
                f'{self.config.endpoint} returned HTTP {response.status_code}: '
                f'{response.text[:500]}'
            )
        if response.status_code != 200:
            raise RuntimeError(
                f'{self.config.endpoint} returned HTTP {response.status_code}: '
                f'{response.text[:500]}'
            )

        data = response.json()
        try:
            if self.config.mode == 'chat':
                return data['choices'][0]['message']['content']
            return data['choices'][0]['text']
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f'unexpected response shape from {self.config.endpoint}: {data}') from exc


class AuthorizationRejectedError(RuntimeError):
    pass


def append_strict_output_instruction(prompt: str) -> str:
    return prompt.rstrip() + STRICT_OUTPUT_INSTRUCTION


def clean_candidate_output(text: str) -> str:
    text = _strip_code_fences(text.strip('\r\n'))
    text = _drop_common_prefixes(text)

    function_body = _extract_full_function_body(text)
    if function_body:
        return function_body

    lines = text.splitlines()
    start = _first_probable_body_line(lines)
    if start is not None:
        text = '\n'.join(lines[start:])

    return _ensure_function_body_indent(text.strip('\n'))


def _strip_code_fences(text: str) -> str:
    fence_match = re.search(r'```(?:python)?[ \t]*\r?\n?(.*?)```', text, flags=re.IGNORECASE | re.DOTALL)
    if fence_match:
        return fence_match.group(1).strip('\r\n')
    return re.sub(r'^```(?:python)?[ \t]*\r?\n?|\s*```$', '', text, flags=re.IGNORECASE).strip('\r\n')


def _drop_common_prefixes(text: str) -> str:
    prefixes = (
        'Here is the function body:',
        'Here is the Python function body:',
        'Sure, here is the function body:',
        'The function body is:',
    )
    stripped = text.strip()
    for prefix in prefixes:
        if stripped.lower().startswith(prefix.lower()):
            return stripped[len(prefix):].strip()
    return text


def _extract_full_function_body(text: str) -> str | None:
    lines = text.splitlines()
    def_line = next((i for i, line in enumerate(lines) if line.lstrip().startswith('def ')), None)
    if def_line is None:
        return None

    candidate = '\n'.join(lines[def_line:])
    try:
        tree = ast.parse(candidate)
    except SyntaxError:
        return None

    function = next((node for node in tree.body if isinstance(node, ast.FunctionDef)), None)
    if function is None:
        return None

    body_lines = candidate.splitlines()[function.body[0].lineno - 1:function.end_lineno]
    return '\n'.join(body_lines) + '\n'


def _first_probable_body_line(lines: list[str]) -> int | None:
    starters = (
        'priorities', 'priority', 'scores', 'score', 'return', 'if ', 'for ',
        'while ', 'bins', 'remaining', 'ratios', 'np.', '#'
    )
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        if line[:1].isspace() or stripped.startswith(starters):
            return index
    return None


def _ensure_function_body_indent(text: str) -> str:
    if not text.strip():
        return ''
    dedented = textwrap.dedent(text).strip('\n')
    return textwrap.indent(dedented, '    ') + '\n'
