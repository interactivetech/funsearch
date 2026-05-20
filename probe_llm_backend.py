from __future__ import annotations

from implementation import llm_backend


def main() -> None:
    config = llm_backend.OpenAIBackendConfig.from_env()
    client = llm_backend.OpenAICompatibleClient(config)
    prompt = '''
def priority_v0(item: float, bins: np.ndarray) -> np.ndarray:
    """Returns priority with which we want to add item to each bin."""
    priorities = -bins
    return priorities

def priority_v1(item: float, bins: np.ndarray) -> np.ndarray:
    """Improved version of `priority_v0`."""
'''

    print(f'Endpoint: {config.endpoint}')
    print(f'Mode    : {config.mode}')
    print(f'Model   : {config.model}')
    raw = client.complete(prompt)
    print('Status  : OK')
    print('Raw completion:')
    print(raw)


if __name__ == '__main__':
    main()
