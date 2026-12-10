"""Week13 任务3：中英文混合指令及异常输入测试。"""
from parser_core import build_default_parser


def main():
    parser = build_default_parser()
    # 输入、预期动作、预期目标；None 表示无效输入。
    samples = [
        ('打开宝箱', 'open', '宝箱'),
        ('使用红色药水', 'use_item', '红色药水'),
        ('攻击 史莱姆', 'attack', '史莱姆'),
        ('捡起钥匙', 'pickup', '钥匙'),
        ('移动大厅', 'move', '大厅'),
        ('打击怪物', 'attack', '怪物'),
        ('喝下蓝色药水', 'use_item', '蓝色药水'),
        ('use red potion', 'use_item', 'red potion'),
        ('open chest', 'open', 'chest'),
        ('attack slime', 'attack', 'slime'),
        ('pickup key', 'pickup', 'key'),
        ('go north', 'move', 'north'),
        ('OPEN CHEST', 'open', 'chest'),
        ('  use   RED potion! ', 'use_item', 'red potion'),
        ('打开，宝箱！', 'open', '宝箱'),
        ('打 开 木 门', 'open', '木门'),
        ('ＯＰＥＮ　ＣＨＥＳＴ', 'open', 'chest'),
        ('open 宝箱', 'open', '宝箱'),
        ('使用 red potion', 'use_item', 'red potion'),
        ('攻击slime', 'attack', 'slime'),
        ('', None, ''),
        ('   ', None, ''),
        ('！？！？', None, ''),
        ('【】@#$%^&*', None, ''),
        ('飞向月球', None, ''),
        ('xyz123', None, ''),
        ('打', None, ''),
        ('us', None, ''),
        ('open', None, ''),
        ('打开', None, ''),
    ]
    passed = 0
    for text, action, target in samples:
        cmd = parser.parse(text)
        ok = (not cmd.valid) if action is None else (
            cmd.valid and cmd.action == action and cmd.target == target
        )
        passed += int(ok)
        status = 'PASS' if ok else 'FAIL'
        if cmd.valid:
            print(f'[{status}] {text!r} -> action={cmd.action}, target={cmd.target!r}, priority={cmd.priority}')
        else:
            print(f'[{status}] {text!r} -> 无效或不完整指令，补全建议={cmd.suggestions}')
    print(f'\nTask 3: {passed}/{len(samples)} CHECKS PASSED!')
    if passed != len(samples):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
