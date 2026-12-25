# Foundation 1 · Python 基础

[仓库首页](../../README.md) · [作业要求](https://github.com/west2-online/learn-AI/blob/main/docs/work-2026/foundation/foundation1.md) · [语法笔记](Document.md) · [终端排错](Terminal.md)

四个项目共用一个 [命令行入口](run.py)。在本目录执行 `python3 run.py` 打开菜单，或在命令后加编号直接启动。使用 Python 3.11 或更高版本，无需安装第三方库。

| 运行命令 | 项目 | 第一次运行可以这样试 |
| --- | --- | --- |
| `python3 run.py 1` | [娜比娅偷吃事件](nabia/) | 观察自动对战中角色何时改用防御，以及防御怎样影响下一次伤害。 |
| `python3 run.py 2` | [校园·if 恋](campus/) | 进入角色剧情，选择送礼并输入“奶茶”，查看好感度变化。 |
| `python3 run.py 3` | [宝可梦对战](pokemon/) | 输入 `1 3 5` 组队，选择首发，再按菜单选择技能。 |
| `python3 run.py 4` | [宠物商店](petshop/) | 依次输入 `900`、`dog 2`、`cat 1`、`购买完毕`，查看进货后的库存和余额。 |

## 代码怎么组织

- **自动对战**　[战斗逻辑](nabia/longmen_vs_nabiya.py)根据生命值选择行动。若双方持续防御，50 回合后结束。
- **校园剧情**　[剧情数据](campus/story.py)保存对话和礼物，[游戏流程](campus/game.py)负责切换场景。达到 100 好感度后进入结局。
- **队伍对战**　[属性表](pokemon/element.py)定义克制关系，[对战流程](pokemon/game.py)处理出场、行动和换人。
- **宠物商店**　[模型](petshop/models.py)描述顾客和动物，[商店](petshop/shop.py)管理进货、销售和毛利。退出程序后，本次经营数据不会保留。

## 测试

在本目录运行 `python3 -m unittest discover -v`，检查战斗边界、剧情分支、技能效果和商店结算。
