from pathlib import Path
from typing import Annotated, Literal
from fastapi import FastAPI, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator
from .store import Store

ROOT = Path(__file__).resolve().parents[1]
Scope = Literal["all", "done", "pending"]
Title = Annotated[str, Field(min_length=1, max_length=120)]
Tag = Annotated[str, Field(max_length=20)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Create(Input):
    title: Title
    tag: Tag = ""


class Patch(Input):
    title: Title | None = None
    tag: Tag | None = None
    done: StrictBool | None = None

    @model_validator(mode="after")
    def check(self):
        if not self.model_fields_set or any(getattr(self, k) is None for k in self.model_fields_set):
            raise ValueError("至少提供一个非 null 的字段")
        return self


class Status(Input):
    done: StrictBool


class Task(Create):
    id: int
    done: StrictBool


class Page(BaseModel):
    items: list[Task]
    total: int
    page: int
    size: int
    tags: list[str]
    counts: dict[str, int]


class Result(BaseModel):
    affected: int


def create_app(path):
    app = FastAPI(title="Memento · 待办清单", version="1.0")
    store = Store(path)

    @app.exception_handler(KeyError)
    async def missing(request: Request, exc: KeyError):
        return JSONResponse({"detail": "任务不存在或已删除"}, status_code=404)

    @app.get("/api/tasks", summary="分页查询，支持状态、标题关键词与标签组合筛选")
    def tasks(status: Scope = "all", q: str = Query("", max_length=120),
              tag: str = Query("", max_length=20), page: int = Query(1, ge=1, le=1000000000),
              size: int = Query(6, ge=1, le=100)) -> Page:
        return store.page(status, q, tag, page, size)

    @app.post("/api/tasks", status_code=201, summary="新增待办")
    def add(data: Create) -> Task:
        return store.add(data.title, data.tag)

    @app.patch("/api/tasks", summary="全库切换为已完成或待办，不受页面筛选影响")
    def complete(data: Status) -> Result:
        return {"affected": store.complete(data.done)}

    @app.delete("/api/tasks", summary="按明确指定的状态范围批量逻辑删除")
    def remove(status: Scope) -> Result:
        return {"affected": store.remove(status)}

    @app.get("/api/tasks/{task_id}", summary="按 ID 查询")
    def get(task_id: int) -> Task:
        return store.get(task_id)

    @app.patch("/api/tasks/{task_id}", summary="按 ID 修改标题、标签或完成状态")
    def edit(task_id: int, data: Patch) -> Task:
        return store.edit(task_id, data.model_dump(exclude_unset=True))

    @app.delete("/api/tasks/{task_id}", summary="按 ID 逻辑删除")
    def delete(task_id: int) -> Result:
        return {"affected": store.remove(task_id=task_id)}

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(ROOT/"frontend/index.html")

    @app.get("/vue.js", include_in_schema=False)
    def vue():
        return FileResponse(ROOT/"node_modules/vue/dist/vue.global.prod.js")

    app.mount("/assets", StaticFiles(directory=ROOT/"frontend"))
    return app


def app_factory():
    folder = ROOT/".runtime"
    folder.mkdir(exist_ok=True)
    return create_app(folder/"memento.sqlite3")
