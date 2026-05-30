#!/usr/bin/env python3
import argparse
import json
import os
import sys

DATA_PATH = os.path.expanduser("~/.novel_world.json")

VALID_SECT_TYPES = ["正道", "邪道", "中立"]
VALID_SKILL_LEVELS = ["地阶", "天阶", "仙阶", "神阶"]


def load_data():
    if not os.path.exists(DATA_PATH):
        return {"sects": {}, "skills": {}, "chars": {}}
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_sect(args):
    data = load_data()
    name = args.name
    if name in data["sects"]:
        print(f"错误：门派 '{name}' 已存在")
        sys.exit(1)
    if args.type not in VALID_SECT_TYPES:
        print(f"错误：门派类型必须是以下之一：{', '.join(VALID_SECT_TYPES)}")
        sys.exit(1)
    if not (1 <= args.power <= 10):
        print("错误：实力评级必须在 1-10 之间")
        sys.exit(1)
    data["sects"][name] = {
        "type": args.type,
        "realm": args.realm,
        "power": args.power
    }
    save_data(data)
    print(f"成功添加门派：{name}")


def add_skill(args):
    data = load_data()
    name = args.name
    if name in data["skills"]:
        print(f"错误：功法 '{name}' 已存在")
        sys.exit(1)
    if args.level not in VALID_SKILL_LEVELS:
        print(f"错误：功法等级必须是以下之一：{', '.join(VALID_SKILL_LEVELS)}")
        sys.exit(1)
    if args.sect not in data["sects"]:
        print(f"错误：门派 '{args.sect}' 不存在，请先添加该门派")
        sys.exit(1)
    data["skills"][name] = {
        "sect": args.sect,
        "level": args.level,
        "desc": args.desc
    }
    save_data(data)
    print(f"成功添加工法：{name}")


def add_char(args):
    data = load_data()
    name = args.name
    if name in data["chars"]:
        print(f"错误：角色 '{name}' 已存在")
        sys.exit(1)
    if args.sect not in data["sects"]:
        print(f"错误：门派 '{args.sect}' 不存在，请先添加该门派")
        sys.exit(1)
    skills = [s.strip() for s in args.skills.split(",")] if args.skills else []
    for skill in skills:
        if skill not in data["skills"]:
            print(f"警告：功法 '{skill}' 不存在，已记录但请后续补充")
    data["chars"][name] = {
        "sect": args.sect,
        "realm": args.realm,
        "skills": skills
    }
    save_data(data)
    print(f"成功添加角色：{name}")


def query_char(args):
    data = load_data()
    name = args.name
    if name not in data["chars"]:
        print(f"错误：角色 '{name}' 不存在")
        sys.exit(1)
    char = data["chars"][name]
    sect = data["sects"].get(char["sect"], {})
    print(f"【角色】{name}")
    print(f"  境界：{char['realm']}")
    print(f"  门派：{char['sect']}")
    if sect:
        print(f"    类型：{sect.get('type', '未知')}")
        print(f"    领域：{sect.get('realm', '未知')}")
        print(f"    实力：{sect.get('power', '未知')}")
    print(f"  功法：")
    for skill_name in char["skills"]:
        skill = data["skills"].get(skill_name, {})
        if skill:
            print(f"    - {skill_name}（{skill.get('level', '未知')}）")
            if skill.get("desc"):
                print(f"      {skill['desc']}")
        else:
            print(f"    - {skill_name}（功法信息缺失）")


def check(args):
    data = load_data()
    errors = []
    for char_name, char in data["chars"].items():
        if char["sect"] not in data["sects"]:
            errors.append(f"角色 '{char_name}' 关联的门派 '{char['sect']}' 不存在")
        for skill in char["skills"]:
            if skill not in data["skills"]:
                errors.append(f"角色 '{char_name}' 关联的功法 '{skill}' 不存在")
    for skill_name, skill in data["skills"].items():
        if skill["sect"] not in data["sects"]:
            errors.append(f"功法 '{skill_name}' 关联的门派 '{skill['sect']}' 不存在")
    if errors:
        print("发现以下一致性问题：")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)
    else:
        print("一致性检查通过，所有关联数据均有效")


def main():
    parser = argparse.ArgumentParser(description="玄幻小说世界观管理工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_add_sect = subparsers.add_parser("add-sect", help="添加门派")
    p_add_sect.add_argument("name", help="门派名称")
    p_add_sect.add_argument("--type", required=True, help="门派类型：正道/邪道/中立")
    p_add_sect.add_argument("--realm", required=True, help="所在领域")
    p_add_sect.add_argument("--power", type=int, required=True, help="实力评级 1-10")

    p_add_skill = subparsers.add_parser("add-skill", help="添加工法")
    p_add_skill.add_argument("name", help="功法名称")
    p_add_skill.add_argument("--sect", required=True, help="所属门派")
    p_add_skill.add_argument("--level", required=True, help="功法等级：地阶/天阶/仙阶/神阶")
    p_add_skill.add_argument("--desc", default="", help="功法描述")

    p_add_char = subparsers.add_parser("add-char", help="添加角色")
    p_add_char.add_argument("name", help="角色姓名")
    p_add_char.add_argument("--sect", required=True, help="所属门派")
    p_add_char.add_argument("--realm", required=True, help="当前境界")
    p_add_char.add_argument("--skills", default="", help="掌握功法，逗号分隔")

    p_query = subparsers.add_parser("query-char", help="查询角色信息")
    p_query.add_argument("name", help="角色姓名")

    subparsers.add_parser("check", help="一致性校验")

    args = parser.parse_args()

    if args.command == "add-sect":
        add_sect(args)
    elif args.command == "add-skill":
        add_skill(args)
    elif args.command == "add-char":
        add_char(args)
    elif args.command == "query-char":
        query_char(args)
    elif args.command == "check":
        check(args)


if __name__ == "__main__":
    main()
