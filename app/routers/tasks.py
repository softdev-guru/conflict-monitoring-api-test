from fastapi import APIRouter
from celery.result import AsyncResult

from app.celery_app import celery_app
from app.schemas import TaskStatusResponse

router = APIRouter(prefix='/tasks', tags=['tasks'])


@router.get('/{task_id}', response_model=TaskStatusResponse)
def get_task(task_id: str):
    res = AsyncResult(task_id, app=celery_app)
    payload = None
    if res.successful():
        payload = res.result if isinstance(res.result, dict) else {"result": res.result}
    return TaskStatusResponse(task_id=task_id, status=res.status, result=payload)
