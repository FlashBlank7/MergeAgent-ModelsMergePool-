#!/bin/bash

# 1) 追加 PATH（仅当前会话）
export PATH="$PATH:/home/a/ServiceEndFiles/Workspaces/MergeAgent-ModelsMergePool-"

# 视系统选择下面路径之一
if [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/anaconda3/etc/profile.d/conda.sh"
elif [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/miniconda3/etc/profile.d/conda.sh"
else
    echo "ERROR: conda.sh not found. Edit start.sh to fix path."
    exit 1
fi

conda activate models_merge

# 3) 如果当前目录路径不包含 /backend/ 则跳转
if [[ "$PWD" != *"/backend"* ]]; then
    cd model-merger-web/src/backend || {
        echo "backend dir not found!"
        exit 1
    }
fi

# 4) 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000

