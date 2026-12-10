"""HeroDungeon M5 玩家指令解析核心模块（零依赖，仅使用 Python 标准库）"""
import unicodedata
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class Command:
    raw_text: str
    action: str
    target: str = ""
    priority: int = 1
    valid: bool = True
    suggestions: List[str] = field(default_factory=list)


class TrieNode:
    def __init__(self):
        self.children: Dict[str, "TrieNode"] = {}
        self.is_end: bool = False
        self.word: Optional[str] = None


class Trie:
    """前缀树：支持 O(L) 插入、前缀判断与 Top-K 自动补全"""

    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word.strip().lower():
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_end = True
        node.word = word.strip()

    def _find_node(self, prefix: str) -> Optional[TrieNode]:
        node = self.root
        for ch in prefix.strip().lower():
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def starts_with(self, prefix: str) -> bool:
        return self._find_node(prefix) is not None

    def autocomplete(self, prefix: str, limit: int = 5) -> List[str]:
        start_node = self._find_node(prefix)
        if start_node is None:
            return []
        results: List[str] = []

        def dfs(curr: TrieNode):
            if len(results) >= limit:
                return
            if curr.is_end and curr.word is not None:
                results.append(curr.word)
            for ch in sorted(curr.children.keys()):
                dfs(curr.children[ch])
                if len(results) >= limit:
                    return

        dfs(start_node)
        return results


class CommandRegistry:
    """哈希表指令注册表：动词前缀/精确键 -> (action, priority)"""

    def __init__(self):
        self._table: Dict[str, Tuple[str, int]] = {}

    def register(self, keyword: str, action: str, priority: int = 1) -> None:
        self._table[keyword.strip().lower()] = (action, priority)

    def lookup(self, keyword: str) -> Optional[Tuple[str, int]]:
        return self._table.get(keyword.strip().lower())

    @property
    def keywords(self) -> List[str]:
        return list(self._table.keys())


class CommandParser:
    """统一指令解析器：整合哈希注册表 + Trie 自动补全"""

    PUNCT = "，。！？,.!?;；"

    def __init__(self, registry: CommandRegistry, trie: Trie):
        self.registry = registry
        self.trie = trie

    def normalize(self, text: str) -> str:
        # 全角转半角，统一大小写；标点作为分隔符，保留英文词间空格。
        text = unicodedata.normalize("NFKC", text).lower()
        cleaned = "".join(
            " " if unicodedata.category(ch)[0] in ("P", "S", "C") else ch
            for ch in text
        )
        # 中文相邻字符之间的空格不影响指令识别。
        import re
        cleaned = re.sub(r"(?<=[\u3400-\u9fff])\s+(?=[\u3400-\u9fff])", "", cleaned)
        return " ".join(cleaned.split())

    def parse(self, raw_text: str) -> Command:
        norm = self.normalize(raw_text)
        if not norm:
            return Command(raw_text=raw_text, action="invalid", valid=False,
                           suggestions=self.trie.autocomplete("", limit=5))

        # 1) 优先匹配空格分隔的动词（中英文均可）。
        parts = norm.split(" ", 1)
        hit = self.registry.lookup(parts[0])
        target = parts[1] if len(parts) > 1 else ""

        # 2) 中文无空格指令：仅对中文动词尝试两字前缀。
        if hit is None and len(norm) >= 2 and all(
            "\u3400" <= ch <= "\u9fff" for ch in norm[:2]
        ):
            hit = self.registry.lookup(norm[:2])
            target = norm[2:].strip()

        if hit is not None:
            action, prio = hit
            # 当前注册的动作均需要目标；目标是否存在由游戏模块判断。
            if target and any(ch.isalnum() for ch in target):
                return Command(raw_text=raw_text, action=action, target=target,
                               priority=prio, valid=True)

        # 3) 使用完整规范化前缀，不截断为两个字符。
        suggestions = self.trie.autocomplete(norm, limit=5)
        return Command(raw_text=raw_text, action="unknown", valid=False,
                       suggestions=suggestions)


class GreedyScheduler:
    """贪心多指令调度器：按优先级从高到低依次执行"""

    @staticmethod
    def schedule(commands: List[Command]) -> List[Command]:
        valid_cmds = [c for c in commands if c.valid]
        return sorted(valid_cmds, key=lambda c: c.priority, reverse=True)


def build_default_parser() -> CommandParser:
    reg = CommandRegistry()
    templates = [
        ("使用", "use_item", 10),
        ("use", "use_item", 10),
        ("喝下", "use_item", 10),
        ("捡起", "pickup", 7),
        ("pickup", "pickup", 7),
        ("打开", "open", 6),
        ("open", "open", 6),
        ("攻击", "attack", 5),
        ("打击", "attack", 5),
        ("attack", "attack", 5),
        ("移动", "move", 3),
        ("go", "move", 3),
    ]
    for kw, act, prio in templates:
        reg.register(kw, act, prio)

    trie = Trie()
    vocab = [
        "打开宝箱", "打开木门", "打开铁门", "打击怪物",
        "使用红色药水", "使用蓝色药水", "使用铜钥匙",
        "攻击史莱姆", "攻击骷髅兵", "捡起金币", "捡起钥匙",
        "use red potion", "use blue potion", "use key",
        "open chest", "open door", "attack slime", "go north",
    ]
    for w in vocab:
        trie.insert(w)
    return CommandParser(reg, trie)
