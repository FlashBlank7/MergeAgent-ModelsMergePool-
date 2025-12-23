import numpy as np
import yaml
import os

# pymoo components
from pymoo.operators.sampling.rnd import IntegerRandomSampling
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM

# mergenetic imports
from mergenetic.searcher import Searcher
from mergenetic.merging import SlerpMerger
from mergenetic.utils import ConfigLmEval
from mergenetic.optimization.predefined_problems import (
    CrossLingualMathProblem,
    ConfigPE,
)
from mergenetic import PROJECT_ROOT

PROJECT_ROOT = PROJECT_ROOT / "notebooks"

# lm_eval
from lm_eval.tasks import TaskManager

import os

# ✅ 直接指定本地路径（不用下载）
PROJECT_ROOT = "/home/a/ServiceEndFiles/Workspaces/MergeAgent-ModelsMergePool-"
model_dir = f"/home/a/ServiceEndFiles/Models"

# 本地模型路径
# chinese_model = "/home/a/ServiceEndFiles/Models/Qwen2.5-0.5B-Instruct"
# code_model = "/home/a/ServiceEndFiles/Models/Qwen2.5-Code-0.5B-Instruct"

# 确保路径存在
assert os.path.exists(chinese_model), f"❌ Chinese model not found: {chinese_model}"
assert os.path.exists(code_model), f"❌ Code model not found: {code_model}"

print("✅ Using local models:")
print("  - Chinese:", chinese_model)
print("  - Code   :", code_model)

# INIT CONFIG OBJECT
# config = ConfigLmEval()
# config.additional_templates_folder = "test_task"
# config.bench = "gsm8k"
# MEGENETIC_ENGINE_PATH = f"{PROJECT_ROOT}/model-merger-web/src/backend"
# # STORING TASK PATH
# storing_name_task = "test_task.yaml"
# path_new_task = f"{MEGENETIC_ENGINE_PATH}/{config.additional_templates_folder}/{config.bench}/{storing_name_task}"


# # DOWNLOAD THE YAML FILE IN THE STORING PATH  
# os.system(
#     f"wget -O {path_new_task} https://gist.githubusercontent.com/tommasomncttn/0a8b8126ab809be0ed5a8020c6d790b2/raw/gsm8k-it.yaml"
# )
# print(f"test_task.yaml downloaded to {path_new_task}")


# INIT CONFIG OBJECT
config = ConfigLmEval()
config.additional_templates_folder = "lm_tasks"
config.bench = "gsm8k"
MEGENETIC_ENGINE_PATH = f"{PROJECT_ROOT}/model-merger-web/src/backend/mergenetic"
# STORING TASK PATH
storing_name_task = "gsm8k-it.yaml"
path_new_task = f"{MEGENETIC_ENGINE_PATH}/{config.additional_templates_folder}/{config.bench}/{storing_name_task}"


# DOWNLOAD THE YAML FILE IN THE STORING PATH
# os.system(
#     f"wget -O {path_new_task} https://gist.githubusercontent.com/tommasomncttn/0a8b8126ab809be0ed5a8020c6d790b2/raw/gsm8k-it.yaml"
# )
# print(f"gsm8k-it.yaml downloaded to {path_new_task}")


# WHERE TASK CONFIGURATIONS ARE STORED
path_templates = f"{MEGENETIC_ENGINE_PATH}/{config.additional_templates_folder}"

# A UTILITY CLASS FOR WORKING WITH LM-EVAL-HARNESS TASKS
task_manager = TaskManager(include_path=path_templates)

# DEFINE THE LANGUAGE ID FOR CROSS-LINGUAL TRANSFER.
lang_id = "caillo"

# SPECIFY THE TASK NAME – MATCHES THE YAML FILE SAVED EARLIER IN `additional_templates_folder`.
task_name = "gsm8k-it"

# LOAD THE TASK FROM THE TASK MANAGER.
task = task_manager.load_task_or_group(task_name)[task_name]

print("Task setup complete.")