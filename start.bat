@rem start api server
@call set PATH=%PATH%;F:\CodeField\2025\MergeAgent-ModelsMergePool-


@REM activate env testEnv with conda
@call conda activate testEnv

@REM if already in backend folder, start without cd 
@REM if not in backend folder, cd to backend folder
@if not "%cd%" == "%cd:/backend=%\" (
    cd model-merger-web/src/backend
)
uvicorn main:app --reload --host 0.0.0.0 --port 8000
