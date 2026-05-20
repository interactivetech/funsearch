# implemented by RZ
# profile the experiment using tensorboard

from __future__ import annotations

import os.path
from typing import List, Dict
import logging
import json
from datetime import datetime, timezone
from implementation import code_manipulation

try:
    from torch.utils.tensorboard import SummaryWriter
except ModuleNotFoundError:
    SummaryWriter = None


class Profiler:
    def __init__(
            self,
            log_dir: str | None = None,
            pkl_dir: str | None = None,
            max_log_nums: int | None = None,
            run_metadata: dict | None = None,
    ):
        """
        Args:
            log_dir     : folder path for tensorboard log files.
            pkl_dir     : save the results to a pkl file.
            max_log_nums: stop logging if exceeding max_log_nums.
        """
        logging.getLogger().setLevel(logging.INFO)
        self._log_dir = log_dir
        self._json_dir = os.path.join(log_dir, 'samples')
        os.makedirs(self._json_dir, exist_ok=True)
        self._samples_jsonl_path = os.path.join(log_dir, 'samples.jsonl')
        self._best_program_path = os.path.join(log_dir, 'best_program.py')
        self._best_sample_path = os.path.join(log_dir, 'best_sample.json')
        self._run_metadata = run_metadata or {}
        # self._pkl_dir = pkl_dir
        self._max_log_nums = max_log_nums
        self._num_samples = 0
        self._cur_best_program_sample_order = None
        self._cur_best_program_score = -99999999
        self._evaluate_success_program_num = 0
        self._evaluate_failed_program_num = 0
        self._tot_sample_time = 0
        self._tot_evaluate_time = 0
        self._all_sampled_functions: Dict[int, code_manipulation.Function] = {}

        if log_dir and SummaryWriter is not None:
            self._writer = SummaryWriter(log_dir=log_dir)
        else:
            self._writer = None

        self._each_sample_best_program_score = []
        self._each_sample_evaluate_success_program_num = []
        self._each_sample_evaluate_failed_program_num = []
        self._each_sample_tot_sample_time = []
        self._each_sample_tot_evaluate_time = []

    def _write_tensorboard(self):
        if not self._log_dir or self._writer is None:
            return

        self._writer.add_scalar(
            'Best Score of Function',
            self._cur_best_program_score,
            global_step=self._num_samples
        )
        self._writer.add_scalars(
            'Legal/Illegal Function',
            {
                'legal function num': self._evaluate_success_program_num,
                'illegal function num': self._evaluate_failed_program_num
            },
            global_step=self._num_samples
        )
        self._writer.add_scalars(
            'Total Sample/Evaluate Time',
            {'sample time': self._tot_sample_time, 'evaluate time': self._tot_evaluate_time},
            global_step=self._num_samples
        )

    def _write_json(self, programs: code_manipulation.Function):
        sample_order = programs.global_sample_nums
        sample_order = sample_order if sample_order is not None else 0
        function_str = str(programs)
        score = programs.score
        content = {
            'sample_order': sample_order,
            'function': function_str,
            'score': score
        }
        path = os.path.join(self._json_dir, f'samples_{sample_order}.json')
        with open(path, 'w') as json_file:
            json.dump(content, json_file)

    def register_function(self, programs: code_manipulation.Function):
        if self._max_log_nums is not None and self._num_samples >= self._max_log_nums:
            return

        sample_orders: int = programs.global_sample_nums
        if sample_orders not in self._all_sampled_functions:
            self._num_samples += 1
            self._all_sampled_functions[sample_orders] = programs
            self._record_and_verbose(sample_orders)
            self._write_tensorboard()
            self._write_json(programs)
            self._write_jsonl(programs)

    def _record_and_verbose(self, sample_orders: int):
        function = self._all_sampled_functions[sample_orders]
        # function_name = function.name
        # function_body = function.body.strip('\n')
        function_str = str(function).strip('\n')
        sample_time = function.sample_time
        evaluate_time = function.evaluate_time
        score = function.score
        # log attributes of the function
        print(f'================= Evaluated Function =================')
        print(f'{function_str}')
        print(f'------------------------------------------------------')
        print(f'Score        : {str(score)}')
        print(f'Sample time  : {str(sample_time)}')
        print(f'Evaluate time: {str(evaluate_time)}')
        print(f'Sample orders: {str(sample_orders)}')
        print(f'======================================================\n\n')

        # update best function
        is_best_so_far = function.score is not None and score > self._cur_best_program_score
        function.is_best_so_far = is_best_so_far
        if is_best_so_far:
            self._cur_best_program_score = score
            self._cur_best_program_sample_order = sample_orders

        # update statistics about function
        if score is not None:
            self._evaluate_success_program_num += 1
        else:
            self._evaluate_failed_program_num += 1

        if sample_time:
            self._tot_sample_time += sample_time
        if evaluate_time:
            self._tot_evaluate_time += evaluate_time

        # update ...
        # self._each_sample_best_program_score.append(self._cur_best_program_score)
        # self._each_sample_evaluate_success_program_num.append(self._evaluate_success_program_num)
        # self._each_sample_evaluate_failed_program_num.append(self._evaluate_failed_program_num)
        # self._each_sample_tot_sample_time.append(self._tot_sample_time)
        # self._each_sample_tot_evaluate_time.append(self._tot_evaluate_time)

    def _write_jsonl(self, programs: code_manipulation.Function):
        record = self._sample_record(programs)
        with open(self._samples_jsonl_path, 'a', encoding='utf-8') as json_file:
            json_file.write(json.dumps(record, default=_json_default) + '\n')

        if record.get('is_best_so_far') and record.get('score') is not None:
            with open(self._best_program_path, 'w', encoding='utf-8') as program_file:
                program_file.write(record.get('final_function') or '')
                program_file.write('\n')
            with open(self._best_sample_path, 'w', encoding='utf-8') as sample_file:
                json.dump(record, sample_file, indent=2, default=_json_default)

    def _sample_record(self, programs: code_manipulation.Function) -> dict:
        sample_order = programs.global_sample_nums
        sample_order = sample_order if sample_order is not None else 0
        score = getattr(programs, 'score', None)
        return {
            'sample_order': sample_order,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'backend': self._run_metadata.get('backend'),
            'experiment': self._run_metadata.get('experiment'),
            'dataset': self._run_metadata.get('dataset'),
            'max_samples': self._run_metadata.get('max_samples'),
            'island_id': getattr(programs, 'island_id', None),
            'version_generated': getattr(programs, 'version_generated', None),
            'prompt': getattr(programs, 'prompt', None),
            'raw_llm_output': getattr(programs, 'raw_llm_output', None),
            'parsed_body': getattr(programs, 'parsed_body', getattr(programs, 'body', None)),
            'final_function': str(programs),
            'score': score,
            'scores_per_test': getattr(programs, 'scores_per_test', None),
            'success': score is not None,
            'runs_ok': score is not None,
            'error': getattr(programs, 'error', None),
            'sample_time': getattr(programs, 'sample_time', None),
            'evaluate_time': getattr(programs, 'evaluate_time', None),
            'is_best_so_far': getattr(programs, 'is_best_so_far', False),
        }


def _json_default(value):
    if hasattr(value, 'item'):
        return value.item()
    return str(value)
