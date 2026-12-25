# Memento · 本地待办清单

[返回 Foundation 3](../README.md) · [接口文档](docs/API.md) · [开发过程与验证](docs/Development.md) · [开发反思](docs/Reflection.md)

![Memento 山景插画](frontend/landscape.svg)

Memento 用于管理个人待办。可以按关键词、标签和完成状态查找任务，也可以批量修改或删除。Vue 3 负责页面交互，FastAPI 同时提供页面和 JSON 接口，SQLite 保存任务。运行时只需启动一个服务。

## 在 Mac 上启动

在本目录执行 `zsh start.command`。开发时使用 Python 3.13、Node.js 24 和 npm。首次运行需要联网安装依赖。脚本会先运行六组接口测试，通过后才启动服务。

打开 [待办清单](http://127.0.0.1:8765/) 或 [交互式接口文档](http://127.0.0.1:8765/docs)。在终端按 Ctrl+C 停止。安装中断时可先运行 `zsh setup.command`。

<details>
<summary>手动安装、测试和启动</summary>

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt --cache-dir .runtime/pip
npm ci --ignore-scripts --no-audit --no-fund --cache .runtime/npm
.venv/bin/python -m unittest tests.test_api -v
.venv/bin/python -m uvicorn backend.main:app_factory --factory --host 127.0.0.1 --port 8765
```

</details>

## 用一条任务验证主要功能

1. 新建“完成 AI 实验报告”，设置标签“学习”。刷新页面，确认任务仍在。
2. 点击标题修改内容，勾选圆圈切换完成状态。组合使用关键词、标签和状态，检查任务是否出现在预期列表。默认每页六条。
3. 用测试任务试验批量操作。**批量操作按全库状态执行，当前页和搜索条件不会缩小范围。** 确认前先检查影响数量。

删除会将记录标为不可见，页面没有恢复入口。日常任务保存在 `.runtime/memento.sqlite3`，测试使用临时数据库。应用没有账号隔离，适合在本机单人使用。

## 从界面追到数据库

| 想检查什么 | 代码 |
| --- | --- |
| 表单、筛选和分页怎样更新 | [页面模板](frontend/index.html) · [交互逻辑](frontend/app.js) |
| 输入是否合法、错误如何返回 | [FastAPI 路由](backend/main.py) |
| 查询、更新和删除怎样保存 | [SQLite 操作](backend/store.py) |
| 删除后能否再次修改，筛选能否正确翻页 | [接口测试](tests/test_api.py) |
