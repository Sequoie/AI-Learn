# Memento HTTP API

本机地址为 `http://127.0.0.1:8765`。请求体和响应均使用 JSON。单条操作通过路径中的数字 ID 定位。

| 方法 | 路径 | 输入示例 | 成功响应 |
| --- | --- | --- | --- |
| POST | /api/tasks | `{"title":"实验报告","tag":"学习"}` | 201，创建的任务 |
| GET | /api/tasks/{id} | 无 | 200，任务 |
| PATCH | /api/tasks/{id} | `{"done":true,"tag":"紧急"}` | 200，更新后的任务 |
| DELETE | /api/tasks/{id} | 无 | 200，影响行数 |
| GET | /api/tasks | `?status=pending&q=实验&tag=学习&page=1&size=6` | 200，分页对象 |
| PATCH | /api/tasks | `{"done":false}` | 200，全库状态实际改变的行数 |
| DELETE | /api/tasks | `?status=done` | 200，该范围逻辑删除的行数 |

标题去掉首尾空白后为 1 至 120 字符，标签为 0 至 20 字符，空字符串清空标签。单条 PATCH 至少提供 title、tag、done 之一。done 只接受布尔值。批量修改 true 表示完成全部待办，false 将已完成事项转回待办。

status 支持 all、pending、done。列表默认 all，批量删除必须显式指定。q 匹配标题子串，tag 精确匹配，多个条件同时生效。page 从 1 开始，size 范围 1 至 100，默认 6。结果按 ID 降序，超出末页返回空数组。

```json
{
  "items": [{"id":1,"title":"实验报告","tag":"学习","done":false}],
  "page":1, "size":6, "total":1,
  "counts":{"all":1,"pending":1,"done":0},
  "tags":["学习"]
}
```

total 是筛选后的总数，counts 和 tags 覆盖全库可见任务。影响行数形如 `{"affected":1}`。单条操作遇到不存在或已删除的 ID 返回 404，参数校验失败返回 422。已删除记录不参与后续批量更新、查询或计数。
