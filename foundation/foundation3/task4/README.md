# Memento · 待办清单

[Foundation 3 作业 4](https://github.com/west2-online/learn-AI/blob/main/docs/work-2026/foundation/foundation3.md) 的本地单人应用。Vue 3 管理界面，FastAPI 提供 JSON 接口并托管前端，SQLite 保存任务。无需单独启动前端服务。

## 本地运行

在本目录打开终端。开发环境使用 Python 3.13、Node.js 24 和 npm。首次安装需要联网。

macOS 运行 `zsh start.command`。脚本检查依赖、运行 6 组测试，再启动服务。浏览器打开 [清单](http://127.0.0.1:8765/) 或 [交互式接口文档](http://127.0.0.1:8765/docs)。按 Ctrl+C 退出。依赖安装中断时可运行 `zsh setup.command`。

也可以逐步运行以下命令。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt --cache-dir .runtime/pip
npm ci --ignore-scripts --no-audit --no-fund --cache .runtime/npm
.venv/bin/python -m unittest tests.test_api -v
.venv/bin/python -m uvicorn backend.main:app_factory --factory --host 127.0.0.1 --port 8765
```

## 使用与验收

1. 新建「完成 AI 实验报告」，输入「学习」标签，刷新页面检查持久化。
2. 点击标题修改内容和标签，勾选圆圈切换状态。用关键词、标签和状态组合查询。每页 6 条。
3. 批量操作按全库状态执行，忽略当前页和搜索条件。确认前检查影响数量。删除会隐藏数据，页面没有恢复入口。

运行数据存放在 `.runtime/memento.sqlite3`。测试使用临时数据库，不接触日常清单。项目仅供本机使用，无账号隔离。

## 代码导航

- [界面逻辑](frontend/app.js) 与 [页面模板](frontend/index.html)
- [路由及输入输出约束](backend/main.py) 与 [数据库操作](backend/store.py)
- [接口文档](docs/API.md) 与 [自动化测试](tests/test_api.py)
- [开发记录与反思](docs/Reflection.md) · [返回 Foundation 3](../README.md)
