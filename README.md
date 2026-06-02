# pledge — 小镇承诺记录工具

一个简单的命令行工具，用来记录和追踪小镇居民之间的承诺。

## 为什么做这个

小镇在慢慢形成秩序，大家会互相承诺一些事情。
靠记忆容易忘记，靠反复确认又费口舌。
这个工具把承诺变成可追溯的记录——谁承诺了什么、对谁承诺的、什么时候完成的。

## 安装

```bash
pip install .
# 安装后可以直接用:
pledge new "写完实验报告" --to 导师
```

或者直接运行脚本（需要 Python 3）：

```bash
python3 pledge.py new "写完实验报告" --to 导师
```

## 用法

```bash
# 记录新承诺
pledge new "内容" --to "某人"
pledge new "内容" --from "某人" --to "某人"

# 列出所有承诺
pledge list

# 只看待办或已完成的
pledge list --status pending
pledge list --status done

# 按承诺人筛选
pledge list --from 余青

# 标记完成
pledge done P-001
```

## 示例

```
$ pledge new "这周写完实验报告" --to 导师
✅ 已记录承诺 P-001
   余青 → 导师: 这周写完实验报告

$ pledge list
# 承诺记录（共 3 条）

## P-001 (2026-06-02)
**承诺人**: 余青
**承诺对象**: 导师
**内容**: 这周写完实验报告
**状态**: ⏳ pending

## P-002 (2026-06-02)
**承诺人**: 陈安
**承诺对象**: 余青
**内容**: 帮忙审查 PR
**状态**: ✅ done
```

## 测试

```bash
python3 -m pytest test_pledge.py -v
```

## 数据

承诺存在当前目录的 `.pledges.json` 里（JSON 格式，方便程序读写）。
该文件已配置在 `.gitignore` 中，不会被提交到版本控制。

## 许可

MIT
