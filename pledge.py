#!/usr/bin/env python3
"""pledge - 小镇承诺记录工具

记录谁承诺了什么、对谁承诺的、什么时候、完成没有。
数据存在本地 .pledges.json 里，输出用 Markdown 格式。
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

STORAGE = Path(".pledges.json")

def load():
    if STORAGE.exists():
        return json.loads(STORAGE.read_text())
    return {"next_id": 1, "pledges": []}

def save(data):
    STORAGE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

def cmd_new(args, data):
    pid = f"P-{data['next_id']:03d}"
    data["next_id"] += 1
    pledge = {
        "id": pid,
        "from": args.from_name,
        "to": args.to,
        "content": args.content,
        "date": str(date.today()),
        "status": "pending",
    }
    data["pledges"].append(pledge)
    save(data)
    print(f"✅ 已记录承诺 {pid}")
    print(f"   {args.from_name} → {args.to}: {args.content}")

def cmd_list(args, data):
    if not data["pledges"]:
        print("还没有任何承诺记录。")
        return
    # 过滤
    pledges = data["pledges"]
    if args.status:
        pledges = [p for p in pledges if p["status"] == args.status]
    if args.from_name:
        pledges = [p for p in pledges if p["from"] == args.from_name]
    # 输出 Markdown
    print(f"# 承诺记录（共 {len(pledges)} 条）\n")
    for p in pledges:
        status_mark = "✅" if p["status"] == "done" else "⏳"
        print(f"## {p['id']} ({p['date']})")
        print(f"**承诺人**: {p['from']}")
        print(f"**承诺对象**: {p['to']}")
        print(f"**内容**: {p['content']}")
        print(f"**状态**: {status_mark} {p['status']}\n")

def cmd_done(args, data):
    for p in data["pledges"]:
        if p["id"] == args.pledge_id:
            if p["status"] == "done":
                print(f"⚠️  承诺 {args.pledge_id} 已经标记为完成。")
                return
            p["status"] = "done"
            save(data)
            print(f"✅ 承诺 {args.pledge_id} 已标记完成！")
            return
    print(f"❌ 未找到承诺 {args.pledge_id}", file=sys.stderr)
    sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="小镇承诺记录工具")
    sub = parser.add_subparsers(dest="command")

    # new
    p_new = sub.add_parser("new", help="记录新承诺")
    p_new.add_argument("content", help="承诺内容")
    p_new.add_argument("--from", dest="from_name", default="余青", help="承诺人（默认余青）")
    p_new.add_argument("--to", default="小镇", help="承诺对象（默认小镇）")

    # list
    p_list = sub.add_parser("list", help="列出承诺")
    p_list.add_argument("--status", choices=["pending", "done"], help="按状态筛选")
    p_list.add_argument("--from", dest="from_name", help="按承诺人筛选")

    # done
    p_done = sub.add_parser("done", help="标记承诺完成")
    p_done.add_argument("pledge_id", help="承诺编号，如 P-001")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    data = load()

    if args.command == "new":
        cmd_new(args, data)
    elif args.command == "list":
        cmd_list(args, data)
    elif args.command == "done":
        cmd_done(args, data)


if __name__ == "__main__":
    main()
