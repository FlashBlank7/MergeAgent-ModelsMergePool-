from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import uuid
import shutil
import asyncio
from typing import List, Optional, Dict, Any
import logging
from managers.TaskManager import task_queue_manager

# 导入模型融合器
from model_merger import merger

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(title="模型融合系统", description="基于Mergenetic的模型融合Web界面")

# 配置静态文件服务
# 假设前端文件位于 backend/static 目录下
# static_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
# if os.path.exists(static_dir):
#     app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
# else:
#     print(f"警告: 静态文件目录不存在: {static_dir}")
#     print("请确保前端文件已正确放置")

from fastapi.responses import FileResponse

static_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")

if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    print(f"Mounted static files from: {static_dir}")
    @app.get("/")
    async def serve_index():
        return FileResponse(os.path.join(static_dir, "index.html"))
else:
    print(f"⚠ Frontend not found: {static_dir}")


 
# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的前端地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建必要的目录
UPLOAD_DIR = "uploads"
MERGED_MODELS_DIR = "merged_models"
CONFIG_DIR = "configs"
RESULTS_DIR = "results"

for directory in [UPLOAD_DIR, MERGED_MODELS_DIR, CONFIG_DIR, RESULTS_DIR]:
    os.makedirs(directory, exist_ok=True)

# 定义模型
class MergeRequest(BaseModel):
    model_paths: List[str]
    weights: List[float]
    merge_method: str = "linear"
    dtype: str = "float16"



class MergeResult(BaseModel):
    success: bool
    message: str
    merged_model_path: Optional[str] = None
    evaluation_result: Optional[dict] = None

# 模拟任务存储
merge_tasks = {}

# 只有当前端静态文件不存在时，才提供这个根路径响应
# 如果提供了静态文件，FastAPI会自动提供index.html
@app.get("/api/")
async def api_root():
    return {"message": "模型融合API服务正在运行"}

@app.post("/api/upload-model")
async def upload_model(file: UploadFile = File(...)):
    """上传模型文件"""
    try:
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1]
        file_path = os.path.join(UPLOAD_DIR, f"{file_id}{file_extension}")
        
        # 保存文件
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"模型文件上传成功: {file_path}")
        return {"file_id": file_id, "file_path": file_path}
    except Exception as e:
        logger.error(f"模型文件上传失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"文件上传失败: {str(e)}")

@app.get("/api/local-models")
async def list_local_models():
    """列出本地可用的模型"""
    try:
        # 在实际应用中，这里应该扫描指定的模型存储目录
        # 扫描本地模型目录 /home/a/ServiceEndFilesOnWork/Models
        models = []
        base_dir = "/home/a/ServiceEndFiles/Models"
        if os.path.isdir(base_dir):
            for name in os.listdir(base_dir):
                full_path = os.path.join(base_dir, name)
                # 简单判断：如果是目录或常见模型后缀，则视为模型
                if os.path.isdir(full_path) or name.lower().endswith(('.bin', '.pt', '.pth', '.safetensors')):
                    models.append({"name": name, "path": full_path})
            return models
        else:
            logger.warning(f"本地模型目录不存在: {base_dir}")
        
        # models = [
        #     {"name": "模型1", "path": "/path/to/model1"},
        #     {"name": "模型2", "path": "/path/to/model2"},
        #     {"name": "模型3", "path": "/path/to/model3"}
        # ]
        # return models
    except Exception as e:
        logger.error(f"获取本地模型列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取模型列表失败: {str(e)}")

@app.get("/api/merge-methods")
async def get_merge_methods():
    """获取可用的融合方法"""
    try:
        methods = merger.list_available_methods()
        return {"methods": methods}
    except Exception as e:
        logger.error(f"获取融合方法列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取融合方法列表失败: {str(e)}")

# 使用FastAPI提供的BackgroundTasks类，不再自定义



@app.post("/api/merge-models")
async def merge_models(request: MergeRequest, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())
    # if True:
    #     return {"task_id": task_id, "status": "任务已提交"}
    """开始模型融合任务"""
    try:
        # 生成任务ID
        task_id = str(uuid.uuid4())
        
        # 保存任务信息
        merge_tasks[task_id] = {
            "status": "pending",
            "request": request,
            "result": None
        }
        
        # 添加到后台任务
        background_tasks.add_task(perform_merge, task_id, request)
        
        return {"task_id": task_id, "status": "任务已提交"}
    except Exception as e:
        logger.error(f"提交融合任务失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"任务提交失败: {str(e)}")

@app.get("/api/task-status/{task_id}")
async def get_task_status(task_id: str):
    """获取任务状态"""
    if task_id not in merge_tasks:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    task = merge_tasks[task_id]
    return {
        "task_id": task_id,
        "status": task["status"],
        "result": task.get("result")
    }


def perform_merge(task_id: str, request: MergeRequest):
    """执行模型融合的后台任务"""
    try:
        # 更新任务状态
        merge_tasks[task_id]["status"] = "running"
        
        logger.info(f"开始执行模型融合任务 {task_id}")
        
        # 调用模型融合器执行融合
        merge_result = merger.merge_models(
            model_paths=request.model_paths,
            weights=request.weights,
            merge_method=request.merge_method,
            dtype=request.dtype
        )
        
        if not merge_result["success"]:
            # 融合失败
            merge_tasks[task_id]["status"] = "failed"
            merge_tasks[task_id]["result"] = {
                "success": False,
                "message": merge_result["message"]
            }
            return
        
        # 融合成功后进行模型评估
        evaluation_result = merger.evaluate_model(merge_result["merged_model_path"])
        
        # 更新任务结果
        merge_tasks[task_id]["status"] = "completed"
        merge_tasks[task_id]["result"] = {
            "success": True,
            "message": "模型融合和评估成功",
            "merged_model_path": merge_result["merged_model_path"],
            "evaluation_result": evaluation_result["evaluation"] if evaluation_result["success"] else None,
            "merge_details": {
                "method": request.merge_method,
                "models": request.model_paths,
                "weights": request.weights
            }
        }
        
        logger.info(f"模型融合任务 {task_id} 完成")
        
    except Exception as e:
        logger.error(f"模型融合任务 {task_id} 失败: {str(e)}")
        merge_tasks[task_id]["status"] = "failed"
        merge_tasks[task_id]["result"] = {
            "success": False,
            "message": f"融合失败: {str(e)}"
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)